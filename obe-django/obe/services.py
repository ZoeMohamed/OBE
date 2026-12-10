"""Transactional operations. The generic admin cannot edit official results directly."""
import hashlib
import json
import uuid
from decimal import Decimal, ROUND_HALF_UP
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import (
    Count, DecimalField, ExpressionWrapper, F, OuterRef, Subquery, Sum,
)
from django.utils import timezone
from .models import *
from .permissions import domain_user, require_role


def audit(actor, action, before, after, **target):
    body={'before':before,'after':after}
    canonical=json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(',',':'),default=str)
    key=str(uuid.uuid4())
    doc=JsonDocument.objects.create(kind='audit_snapshots',json_file='database',json_key=key,
        sha256=hashlib.sha256(canonical.encode()).hexdigest(),body=json.loads(canonical))
    AuditLog.objects.create(actor=actor,action=action,snapshot=doc,timestamp=timezone.now(),**target)


def check_rps_complete(rps):
    """Syarat isi RPS. Dipakai saat dosen mengajukan dan saat GPM memverifikasi."""
    outcomes=RpsCpmk.objects.filter(rps=rps)
    if not outcomes.exists():raise ValidationError('CPMK belum tersedia.')
    assessments=Assessment.objects.filter(rps=rps,status='Published')
    if sum((a.course_weight for a in assessments),Decimal(0))!=1:raise ValidationError('Jumlah bobot assessment Published harus 1.')
    for rc in outcomes:
        maps=CpmkCplMap.objects.filter(rps_cpmk=rc,status='Approved')
        if not maps.exists() or not AssessmentCpmkMap.objects.filter(rps_cpmk=rc,assessment__in=assessments).exists():
            raise ValidationError('Rantai CPMK-CPL-assessment belum lengkap.')
        for m in maps:
            if m.course_cpl_map.curriculum_course_id!=rps.class_ref.curriculum_course_id:
                raise ValidationError('Mapping CPL bukan milik kurikulum/MK kelas ini.')
    for a in assessments:
        mappings=AssessmentCpmkMap.objects.filter(assessment=a)
        if sum((m.weight for m in mappings),Decimal(0))!=1 or mappings.exclude(rps_cpmk__rps=rps).exists():
            raise ValidationError('Alokasi assessment tidak valid.')
        rubric=Rubric.objects.filter(assessment=a,status='Published').order_by('-version').first()
        if rubric is None or sum((r.max_score for r in RubricItem.objects.filter(rubric=rubric)),Decimal(0))!=a.max_score:
            raise ValidationError('Rubrik Published harus lengkap dengan total poin sesuai assessment.')
    if RpsMeeting.objects.filter(rps=rps).count()!=16:raise ValidationError('RPS harus memuat 16 pertemuan.')


@transaction.atomic
def verify_rps(user, pk):
    rps=Rps.objects.select_for_update().get(pk=pk)
    actor=require_role(user,['GPM'],rps.class_ref_id)
    if rps.author_id==actor.id:raise ValidationError('Pembuat RPS tidak dapat memverifikasi RPS sendiri.')
    if rps.status!='Submitted':raise ValidationError('RPS harus berstatus Submitted.')
    check_rps_complete(rps)
    rps.status='Verified';rps.verified_by=actor;rps.verified_at=timezone.now();rps.full_clean();rps.save()
    Approval.objects.create(rps=rps,submitted_by=rps.author,reviewer=actor,from_status='Submitted',to_status='Verified',comment='Verifikasi struktur oleh layanan Django',decided_at=rps.verified_at)
    audit(actor,'VerifyRPS',{'status':'Submitted'},{'status':'Verified'},rps=rps)


VERIFIER_ID='SYS-VERIFIKATOR'


def system_verifier():
    """Akun sistem pengganti aplikasi verifikator RPS yang direncanakan terpisah (AR-34)."""
    verifier,_=AppUser.objects.get_or_create(pk=VERIFIER_ID,defaults={
        'name':'Aplikasi Verifikator','email':'verifikator@sistem.invalid','status':'Active'})
    return verifier


@transaction.atomic
def submit_and_verify_rps(user, pk):
    """AR-33: RPS yang diajukan langsung Verified. Pemeriksaan kelengkapan tetap sama dengan verify_rps."""
    submit_rps(user,pk)
    rps=Rps.objects.select_for_update().get(pk=pk)
    verifier=system_verifier()
    rps.status='Verified';rps.verified_by=verifier;rps.verified_at=timezone.now();rps.full_clean();rps.save()
    Approval.objects.create(rps=rps,submitted_by=rps.author,reviewer=verifier,from_status='Submitted',to_status='Verified',
        comment='Verifikasi otomatis. Asumsi: verifikasi dilakukan aplikasi verifikator terpisah.',decided_at=rps.verified_at)
    audit(domain_user(user),'AutoVerifyRPS',{'status':'Submitted'},{'status':'Verified','verifikator':VERIFIER_ID},rps=rps)
    return rps


@transaction.atomic
def return_rps(user, pk, reason):
    """GPM returns a submitted version intact; its decision remains auditable."""
    rps=Rps.objects.select_for_update().get(pk=pk)
    actor=require_role(user,['GPM'],rps.class_ref_id)
    if rps.author_id==actor.id:raise ValidationError('Pembuat RPS tidak dapat meninjau RPS sendiri.')
    if rps.status!='Submitted':raise ValidationError('Hanya RPS Submitted yang dapat dikembalikan.')
    reason=str(reason or '').strip()
    if not reason:raise ValidationError('Catatan perbaikan wajib diisi.')
    if len(reason)>4000:raise ValidationError('Catatan perbaikan maksimal 4000 karakter.')
    rps.status='Draft';rps.submitted_at=None;rps.verified_by=None;rps.verified_at=None
    rps.full_clean();rps.save()
    Approval.objects.create(rps=rps,submitted_by=rps.author,reviewer=actor,
        from_status='Submitted',to_status='Draft',comment=reason,decided_at=timezone.now())
    audit(actor,'ReturnRPS',{'status':'Submitted'},{'status':'Draft','reason':reason},rps=rps)


@transaction.atomic
def submit_rps(user, pk):
    """K-11: Dosen Pengampu mengajukan RPS Draft agar diperiksa GPM."""
    rps=Rps.objects.select_for_update().get(pk=pk)
    actor=require_role(user,['DOSEN_PENGAMPU'],rps.class_ref_id)
    if rps.status!='Draft':raise ValidationError('Hanya RPS Draft yang dapat diajukan.')
    if Rps.objects.filter(class_ref_id=rps.class_ref_id,version__gt=rps.version).exists():
        raise ValidationError('Ada versi RPS yang lebih baru. Ajukan versi terbaru.')
    if Rps.objects.filter(class_ref_id=rps.class_ref_id,status='Submitted').exists():
        raise ValidationError('Masih ada RPS kelas ini yang menunggu verifikasi GPM.')
    check_rps_complete(rps)
    rps.status='Submitted';rps.submitted_at=timezone.now();rps.full_clean();rps.save()
    audit(actor,'SubmitRPS',{'status':'Draft'},{'status':'Submitted'},rps=rps)


@transaction.atomic
def release_score(user, pk):
    score=Score.objects.select_for_update().select_related('assessment__rps','enrollment').get(pk=pk)
    actor=require_role(user,['DOSEN_PENGAMPU'],score.enrollment.class_ref_id)
    if score.status!='Draft':raise ValidationError('Hanya nilai Draft yang dapat dirilis.')
    if score.assessment.rps.class_ref_id!=score.enrollment.class_ref_id:raise ValidationError('Assessment dan enrollment berbeda kelas.')
    if score.assessment.rps.status!='Verified':raise ValidationError('RPS harus Verified sebelum nilai dirilis.')
    if score.raw_score<0 or score.raw_score>score.assessment.max_score:raise ValidationError('Nilai di luar rentang.')
    items=RubricScore.objects.filter(score=score).select_related('rubric_item__rubric')
    rubric=Rubric.objects.filter(assessment=score.assessment,status='Published').order_by('-version').first()
    if not rubric:raise ValidationError('Rubrik belum Published.')
    expected=set(RubricItem.objects.filter(rubric=rubric).values_list('id',flat=True))
    if set(items.values_list('rubric_item_id',flat=True))!=expected:raise ValidationError('Skor kriteria rubrik belum lengkap.')
    if any(x.points<0 or x.points>x.rubric_item.max_score for x in items):raise ValidationError('Nilai kriteria di luar rentang.')
    total=sum((x.points for x in items),Decimal(0))
    if total!=score.raw_score or total!=score.rubric_score_total:raise ValidationError('Total skor rubrik tidak sama dengan raw_score.')
    score.status='Released';score.released_at=timezone.now();score.graded_by=actor;score.full_clean();score.save()
    audit(actor,'ReleaseScore',{'status':'Draft'},{'status':'Released','raw_score':score.raw_score},score=score)


@transaction.atomic
def release_class_scores(user, class_id):
    """K-13: rilis semua nilai Draft satu kelas. Satu nilai gagal, semuanya batal."""
    require_role(user,['DOSEN_PENGAMPU'],class_id)
    rps=Rps.objects.filter(class_ref_id=class_id,status='Verified').order_by('-version').first()
    if not rps:raise ValidationError('RPS kelas ini belum Verified.')
    drafts=list(Score.objects.filter(enrollment__class_ref_id=class_id,assessment__rps=rps,status='Draft')
        .values_list('id','enrollment__student__nim','assessment__code'))
    if not drafts:raise ValidationError('Tidak ada nilai Draft untuk dirilis.')
    for pk,nim,code in drafts:
        try:release_score(user,pk)
        except ValidationError as exc:
            raise ValidationError(f'{nim} {code}: {" ".join(exc.messages)} Tidak ada nilai yang dirilis.')
    return len(drafts)


@transaction.atomic
def close_cqi(user, pk):
    cqi=Cqi.objects.select_for_update().get(pk=pk)
    actor=require_role(user,['GPM'],cqi.achievement.run.class_ref_id)
    if cqi.owner_id==actor.id:raise ValidationError('Owner tidak boleh memverifikasi CQI sendiri.')
    if cqi.status=='Closed':raise ValidationError('CQI sudah Closed.')
    actions=CqiAction.objects.filter(cqi=cqi)
    if not actions.exists() or actions.exclude(status='Completed').exists():raise ValidationError('Semua aksi harus selesai.')
    if any(not Evidence.objects.filter(cqi_action=a).exists() for a in actions):raise ValidationError('Setiap aksi memerlukan evidence implementasi.')
    ver=CqiVerification.objects.filter(cqi=cqi,result='Effective',verifier=actor).select_related('followup_achievement__target_ref__period','evidence').order_by('-verified_at').first()
    if not ver:raise ValidationError('Perlu verifikasi Effective oleh verifier yang menutup CQI.')
    original=cqi.achievement;follow=ver.followup_achievement
    if follow.scope!='Class' or follow.status!='Achieved' or follow.target_ref.period.starts_on<=original.target_ref.period.starts_on:
        raise ValidationError('Pengukuran ulang harus tercapai pada periode berikutnya.')
    if (follow.target_ref.cpl_id,follow.target_ref.cpmk_id)!=(original.target_ref.cpl_id,original.target_ref.cpmk_id):
        raise ValidationError('Outcome pengukuran ulang tidak sama.')
    if not ver.evidence.cqi_action_id or ver.evidence.cqi_action.cqi_id!=cqi.id:raise ValidationError('Bukti verifikasi bukan milik CQI ini.')
    before=cqi.status;cqi.status='Closed';cqi.closed_at=timezone.now();cqi.save()
    Approval.objects.create(cqi=cqi,submitted_by=cqi.owner,reviewer=actor,from_status=before,to_status='Closed',comment='Evidence dan efektivitas diverifikasi',decided_at=cqi.closed_at)
    audit(actor,'CloseCQI',{'status':before},{'status':'Closed'},cqi=cqi)


@transaction.atomic
def calculate_class(user, pk):
    cl=ClassSection.objects.select_for_update().get(pk=pk)
    actor=require_role(user,['KAPRODI','GPM','DOSEN_PENGAMPU'],cl.id)
    # A teaching role must additionally be assigned to this class.
    if not user.is_superuser and not UserRole.objects.filter(user=actor,program=cl.curriculum_course.curriculum.program,role__code__in=['KAPRODI','GPM']).exists():
        require_role(user,['DOSEN_PENGAMPU'],cl.id)
    rps=Rps.objects.filter(class_ref=cl,status='Verified').order_by('-version').first()
    if not rps:raise ValidationError('Tidak ada RPS Verified.')
    targets=OutcomeTarget.objects.filter(period=cl.period,formula__program=cl.curriculum_course.curriculum.program)
    if targets.exclude(formula__code='WEIGHTED-ATTAINMENT').exists():raise ValidationError('Formula policy ini belum didukung mesin perhitungan.')
    if not targets.exists():raise ValidationError('Target belum ditetapkan.')
    formula=targets.first().formula
    if targets.exclude(formula=formula).exists():raise ValidationError('Satu run memerlukan satu formula version.')
    rows=list(Score.objects.filter(enrollment__class_ref=cl,assessment__rps=rps).order_by('id').values('id','status','raw_score','attempt'))
    run=CalculationRun.objects.create(class_ref=cl,formula=formula,started_at=timezone.now(),completed_at=timezone.now(),status='Running',input_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,default=str).encode()).hexdigest())
    processed=0
    for target in targets:
        if target.cpmk_id:
            rc=RpsCpmk.objects.filter(rps=rps,cpmk=target.cpmk).first()
            paths=[(rc,Decimal(1),None)] if rc else []
        else:
            maps=CpmkCplMap.objects.filter(rps_cpmk__rps=rps,course_cpl_map__cpl=target.cpl,status='Approved').select_related('rps_cpmk','course_cpl_map')
            paths=[(m.rps_cpmk,m.contribution*m.course_cpl_map.contribution,m) for m in maps]
        if not paths:continue
        if target.set_at>timezone.now():raise ValidationError('Target belum efektif.')
        path_total=sum(p[1] for p in paths);members=[]
        for en in Enrollment.objects.filter(class_ref=cl):
            sources=[];valid=True
            for rc,weight,cm in paths:
                mappings=list(AssessmentCpmkMap.objects.filter(rps_cpmk=rc,assessment__status='Published').select_related('assessment'))
                denom=sum((m.assessment.course_weight*m.weight for m in mappings),Decimal(0))
                if denom==0:raise ValidationError('Outcome tidak memiliki assessment berbobot.')
                for m in mappings:
                    # Latest attempt must be Released; a newer Draft excludes this student-outcome.
                    score=Score.objects.filter(enrollment=en,assessment=m.assessment).order_by('-attempt').first()
                    if not score or score.status!='Released':valid=False;break
                    coeff=(m.assessment.course_weight*m.weight/denom*weight/path_total).quantize(Decimal('.00000001'))
                    normalized=score.raw_score/score.assessment.max_score*100
                    sources.append((score,m,cm,coeff,normalized))
                if not valid:break
            if not valid:continue
            value=sum(s[3]*s[4] for s in sources).quantize(Decimal('.00000001'))
            a=Achievement.objects.create(run=run,target_ref=target,scope='Student',student=en.student,value=value,target=target.threshold,unit='score_0_100',valid_count=1,attained_count=int(value>=target.threshold),status='Achieved' if value>=target.threshold else 'Not Achieved')
            AchievementSource.objects.bulk_create([AchievementSource(achievement=a,score=s,assessment_map=m,cpmk_cpl_map=cm,coefficient=c,standardized_score=v) for s,m,cm,c,v in sources])
            members.append(a)
        if not members:raise ValidationError('Tidak ada mahasiswa valid. Run dibatalkan; tidak membuat capaian 0% palsu.')
        attained=sum(a.value>=target.threshold for a in members);value=Decimal(attained)*100/len(members)
        agg=Achievement.objects.create(run=run,target_ref=target,scope='Class',student=None,value=value,target=target.target_percent,unit='percent_students',valid_count=len(members),attained_count=attained,status='Achieved' if value>=target.target_percent else 'Not Achieved')
        AchievementMember.objects.bulk_create([AchievementMember(achievement=agg,member_id=a.id) for a in members])
        if agg.status=='Not Achieved':
            Cqi.objects.create(achievement=agg,code='CQI-'+str(uuid.uuid4())[:12],finding=f'Capaian {value:.2f}% di bawah target {target.target_percent}%',root_cause='Menunggu analisis dosen/GPM',disposition='CQI Action',owner=actor,due_on=timezone.localdate()+timezone.timedelta(days=30),status='Open',created_at=timezone.now())
        processed+=1
    if not processed:raise ValidationError('Tidak ada target yang dipetakan ke RPS.')
    run.status='Completed';run.completed_at=timezone.now();run.save()
    return run


def sum_weighted_course_contributions(course_rows, weight_total):
    """Return CPL as a SUM of weighted MK contributions, never an average.

    ``weight_total`` is the incoming raw MK weight for a CPL (the handwritten
    ``140`` example). Each course factor is ``raw_weight / weight_total``;
    after that normalization the engine only sums the contributions.
    """
    total=Decimal(str(weight_total))
    if total<=0:return Decimal('0'),[]
    result=[];cpl_value=Decimal('0')
    for row in course_rows:
        score=Decimal(str(row['mk_cpl_score']))
        raw_weight=Decimal(str(row['raw_course_weight']))
        factor=raw_weight/total
        contribution=score*factor
        result.append({**row,'course_factor':factor,'final_contribution':contribution})
        cpl_value+=contribution
    return cpl_value.quantize(Decimal('.00000001')),result


def _round2(value):
    """Two-decimal display rounding that matches manual calculation (half up)."""
    return Decimal(value).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)


def imported_semester_for_period(period, cohort_year):
    """Return the workbook semester represented by an academic period.

    Historical imports contain repeated course codes (for example MEP/JK) in
    more than one offering.  ``CurriculumCourse.semester`` is therefore not a
    safe discriminator: it is a property of the course code, not of a class
    offering.  The workbook's ``Mhs-SmtN``/``Akm-SmtN`` sheets are ordered by
    the cohort's academic timeline, so derive N from the class period instead.

    August--January is semester 1 of an academic year and February--July is
    semester 2.  A missing date is deliberately returned as ``None`` instead
    of guessing.
    """
    if period is None or period.starts_on is None or cohort_year is None:
        return None
    ganjil = period.starts_on.month >= 8
    # Tahun akademik dimulai Agustus. Periode GENAP (Februari--Juli) masih
    # milik tahun akademik yang dibuka Agustus tahun kalender SEBELUMNYA,
    # jadi tahun kalendernya harus dimundurkan satu sebelum dihitung.
    # Tanpa koreksi ini angkatan 2022 membaca Feb 2023 sebagai semester 4,
    # padahal itu semester 2.
    academic_year_offset = period.starts_on.year - int(cohort_year) - (0 if ganjil else 1)
    return academic_year_offset * 2 + (1 if ganjil else 2)


# Ambang nilai MK->CPL yang masih dianggap lulus, pada skala 0..100. Nilai 60
# setara 6 dari 10 pada badge halaman detail mahasiswa; di bawah atau sama
# dengan ini baris MK ditandai merah.
MK_PASS_THRESHOLD = Decimal('60')


def measured_cpl_value(points, raw_weights, weight_total):
    """Nilai CPL = SUM(poin MK) / SUM(faktor MK yang sudah keluar).

    ``points`` are the displayed MK contributions (nilai MK->CPL * faktor MK),
    ``raw_weights`` the raw MK->CPL weights of those same MK and
    ``weight_total`` the raw weight of every MK mapped to the CPL. The measured
    share becomes the divisor, so an MK without results is left out instead of
    counting as zero. When every MK is measured the share is exactly 1 and the
    value equals the plain sum of points.

    Returns ``(value, coverage_percent)``; value is None if nothing is measured.
    """
    total=Decimal(str(weight_total))
    measured=sum((Decimal(str(weight)) for weight in raw_weights),Decimal('0'))
    if total<=0 or measured<=0:return None,Decimal('0.00')
    share=measured/total
    points_total=sum((Decimal(str(point)) for point in points),Decimal('0'))
    return _round2(points_total/share),_round2(share*100)


# Cadangan bila kurikulum belum punya angka sendiri di kolom total_points.
CURRICULUM_POINT_BUDGET = Decimal('144')


def cpl_point_budget(curriculum_id, budget=None):
    """Bagi anggaran poin kurikulum ke CPL, proporsional SKS.

    Aturan dari prodi: 144 SKS dibagi ke CPL menurut bobot SKS mata kuliah yang
    memetakannya, dan poin ditulis sebagai bilangan bulat. CPL tanpa MK
    terpetakan otomatis mendapat 0 dan tidak muncul dalam perhitungan --
    bukan dihitung sebagai nilai nol.

    Mengembalikan ``(poin_per_cpl, poin_per_mk)`` dengan kunci ``cpl_id`` dan
    ``(cpl_id, curriculum_course_id)``.
    """
    if budget is None:
        # Anggaran diambil dari kurikulum, bukan dari konstanta kode, supaya
        # prodi bisa mengubahnya lewat Admin tanpa menyentuh program.
        budget=(Curriculum.objects.filter(pk=curriculum_id)
            .values_list('total_points',flat=True).first() or CURRICULUM_POINT_BUDGET)
    sks={}
    for row in (CourseCplMap.objects
        .filter(status='Approved',cpl__curriculum_id=curriculum_id)
        .values('cpl_id','curriculum_course_id','curriculum_course__course__credits')
        .distinct()):
        sks[(row['cpl_id'],row['curriculum_course_id'])]=Decimal(
            str(row['curriculum_course__course__credits'] or 0))
    per_cpl_sks={}
    for (cpl_id,_),credit in sks.items():
        per_cpl_sks[cpl_id]=per_cpl_sks.get(cpl_id,Decimal('0'))+credit
    total=sum(per_cpl_sks.values(),Decimal('0'))
    if total<=0:return {},{}
    # Bulatkan tiap CPL, lalu sisa pembulatan ditaruh pada CPL ber-SKS terbesar
    # supaya jumlahnya tetap persis sama dengan anggaran.
    poin_cpl={}
    for cpl_id,credit in per_cpl_sks.items():
        poin_cpl[cpl_id]=(budget*credit/total).quantize(Decimal('1'),rounding=ROUND_HALF_UP)
    selisih=budget-sum(poin_cpl.values(),Decimal('0'))
    if selisih and poin_cpl:
        terbesar=max(per_cpl_sks,key=lambda k:(per_cpl_sks[k],k))
        poin_cpl[terbesar]+=selisih
    # Paket MK dibulatkan ke bilangan bulat dengan metode sisa terbesar, supaya
    # tiap paket integer TAPI jumlahnya tetap persis sama dengan poin CPL-nya.
    # Bobot CPMK (mis. 90%/10%) tetap berupa porsi, bukan poin -- jadi data
    # pemetaan yang sudah ada tidak perlu diubah.
    poin_mk={}
    per_cpl_mk={}
    for (cpl_id,cc_id),credit in sks.items():
        per_cpl_mk.setdefault(cpl_id,[]).append((cc_id,credit))
    for cpl_id,daftar in per_cpl_mk.items():
        bagi=per_cpl_sks[cpl_id]
        anggaran=poin_cpl[cpl_id]
        if bagi<=0:
            for cc_id,_ in daftar:poin_mk[(cpl_id,cc_id)]=Decimal('0')
            continue
        tepat=[(cc_id,anggaran*credit/bagi) for cc_id,credit in daftar]
        bulat={cc_id:int(nilai) for cc_id,nilai in tepat}
        sisa=int(anggaran)-sum(bulat.values())
        # Sisa pembulatan diberikan ke MK dengan pecahan terbesar lebih dulu.
        urut=sorted(tepat,key=lambda x:(-(x[1]-int(x[1])),x[0]))
        for i in range(sisa):bulat[urut[i%len(urut)][0]]+=1
        for cc_id,_ in daftar:poin_mk[(cpl_id,cc_id)]=Decimal(bulat[cc_id])
    return poin_cpl,poin_mk


def _latest_student_runs(student, until_semester=None):
    class_ids=Enrollment.objects.filter(student=student).values_list('class_ref_id',flat=True)
    runs=(CalculationRun.objects.filter(class_ref_id__in=class_ids,status='Completed')
        .select_related(
            'class_ref__period','class_ref__curriculum_course__course',
            'class_ref__curriculum_course__curriculum'
        ).order_by('class_ref__period__ends_on','completed_at','id'))
    if until_semester:
        # Filter semester kumulatif (AR-52/AR-55): hanya kelas sampai semester ke-N angkatan mahasiswa.
        runs=[run for run in runs if imported_semester_for_period(run.class_ref.period,student.cohort.entry_year)<=until_semester]
    # A repeated course contributes once: use the newest Completed snapshot.
    latest={}
    for run in runs:latest[run.class_ref.curriculum_course_id]=run
    return list(latest.values())


def student_semesters(student):
    """Semester ke-N (relatif angkatan) yang punya data capaian untuk mahasiswa ini."""
    periods=set(CalculationRun.objects.filter(
        class_ref_id__in=Enrollment.objects.filter(student=student).values('class_ref_id'),status='Completed',
    ).values_list('class_ref__period_id',flat=True))
    periods|=set(ImportedCourseResult.objects.filter(student=student).values_list('class_ref__period_id',flat=True))
    return sorted({imported_semester_for_period(p,student.cohort.entry_year) for p in Period.objects.filter(id__in=periods)})


def _final_course_score(student, run, rps_id):
    scores=(Score.objects.filter(
        enrollment__student=student,enrollment__class_ref=run.class_ref,
        assessment__rps_id=rps_id,assessment__status='Published'
    ).select_related('assessment').order_by('assessment_id','-attempt'))
    latest={}
    for score in scores:
        if score.assessment_id not in latest:latest[score.assessment_id]=score
    if not latest or any(score.status!='Released' for score in latest.values()):return None
    return sum((
        score.raw_score/score.assessment.max_score*Decimal(100)*score.assessment.course_weight
        for score in latest.values()
    ),Decimal('0')).quantize(Decimal('.00000001'))


def _incoming_course_weight(cpl_id, version):
    """Raw incoming MK weight for one frozen mapping version of a CPL."""
    return sum((
        row.contribution for row in CourseCplMap.objects.filter(
            cpl_id=cpl_id,version=version,status='Approved'
        )
    ),Decimal('0'))


def _profile_cpmk_results(student, runs):
    """Read frozen CPMK values, including those without a separate CPMK target.

    A CPL source coefficient includes the CPMK's share of that CPL. Dividing
    the weighted sum for that branch by its coefficient sum cancels that share.
    Use just one CPL branch per run/CPMK, never duplicate it across CPLs.
    """
    achievements=list(Achievement.objects.filter(run__in=runs,scope='Student',student=student)
        .select_related('run','target_ref'))
    by_id={a.id:a for a in achievements}
    branches={}
    for source in (AchievementSource.objects.filter(achievement__in=achievements)
            .select_related('assessment_map__rps_cpmk__cpmk','assessment_map__rps_cpmk__rps')
            .order_by('achievement_id','id')):
        rc=source.assessment_map.rps_cpmk
        key=(source.achievement_id,rc.id)
        branch=branches.setdefault(key,{'rc':rc,'weight':Decimal(0),'value':Decimal(0)})
        branch['weight']+=source.coefficient
        branch['value']+=source.standardized_score*source.coefficient
    values={}
    run_by_id={run.id:run for run in runs}
    # Explicit CPMK snapshots take priority over reconstruction from CPL paths.
    for (achievement_id,_),branch in sorted(branches.items(),
            key=lambda item:(by_id[item[0][0]].target_ref.cpmk_id is None,item[0])):
        ach=by_id[achievement_id];rc=branch['rc']
        if not branch['weight']:continue
        value=ach.value if ach.target_ref.cpmk_id else branch['value']/branch['weight']
        values.setdefault((ach.run_id,rc.id),(run_by_id[ach.run_id],rc,value))
    cpl_snapshots={(a.run_id,a.target_ref.cpl_id):a for a in achievements if a.target_ref.cpl_id}
    return list(values.values()),cpl_snapshots


def build_student_cpl_profile(student, until_semester=None):
    """Build an auditable student profile from Django tables.

    Formula:
      RC contribution = RC score * RC->CPL weight
      Nilai MK->CPL   = SUM(RC contributions)
      Faktor MK       = raw MK weight / all incoming raw MK weights
      Poin MK         = Nilai MK->CPL * faktor MK
      Nilai CPL       = SUM(poin MK) / SUM(faktor MK yang sudah keluar)

    With every MK measured SUM(faktor) is exactly 1, so Nilai CPL stays the
    plain SUM of points. MK without a Completed result for the student are
    listed in ``pending_courses`` and left out of the divisor instead of
    counting as zero; ``coverage_percent`` shows the measured share.
    """
    runs=_latest_student_runs(student,until_semester)
    if not runs:return {'groups':[],'average':Decimal('0'),'run_count':0,'warnings':[]}
    rc_results,cpl_snapshots=_profile_cpmk_results(student,runs)
    mapping_ids=[rc.id for _,rc,_ in rc_results]
    mappings=(CpmkCplMap.objects.filter(rps_cpmk_id__in=mapping_ids,status='Approved')
        .select_related(
            'rps_cpmk__cpmk','rps_cpmk__rps',
            'course_cpl_map__cpl','course_cpl_map__curriculum_course__course'
        ))
    mappings_by_rc={}
    for mapping in mappings:mappings_by_rc.setdefault(mapping.rps_cpmk_id,[]).append(mapping)

    course_parts={};course_grade_cache={}
    for run,rps_cpmk,rc_value in rc_results:
        for mapping in mappings_by_rc.get(rps_cpmk.id,[]):
            course_map=mapping.course_cpl_map
            key=(course_map.cpl_id,run.class_ref.curriculum_course_id)
            if key not in course_parts:
                grade_key=(run.id,rps_cpmk.rps_id)
                if grade_key not in course_grade_cache:
                    course_grade_cache[grade_key]=_final_course_score(student,run,rps_cpmk.rps_id)
                course_parts[key]={
                    'cpl':course_map.cpl,
                    'course':run.class_ref.curriculum_course.course,
                    'period':run.class_ref.period,
                    'run':run,
                    'cpl_snapshot':cpl_snapshots.get((run.id,course_map.cpl_id)),
                    'mapping_version':course_map.version,
                    'raw_course_weight':course_map.contribution,
                    'final_course_score':course_grade_cache[grade_key],
                    'rcs':[],
                    'mk_cpl_score':Decimal('0'),
                }
            rc_contribution=rc_value*mapping.contribution
            course_parts[key]['rcs'].append({
                'code':rps_cpmk.cpmk.code,
                'score':rc_value,
                'weight':mapping.contribution,
                'contribution':rc_contribution,
            })
            course_parts[key]['mk_cpl_score']+=rc_contribution

    # Anggaran poin kurikulum: 144 SKS dibagi ke CPL proporsional SKS, lalu
    # tiap CPL dibagi ke MK-nya. Poin inilah paket yang bisa diraih mahasiswa.
    kurikulum_id=None
    for row in course_parts.values():
        kurikulum_id=row['cpl'].curriculum_id;break
    poin_cpl,poin_mk=cpl_point_budget(kurikulum_id) if kurikulum_id else ({},{})

    grouped={};warnings=[];weight_cache={}
    for row in course_parts.values():
        cpl=row['cpl'];cache_key=(cpl.id,row['mapping_version'])
        if cache_key not in weight_cache:
            weight_cache[cache_key]=_incoming_course_weight(*cache_key)
        denominator=weight_cache[cache_key]
        # Freeze the two-decimal RC rows shown in the trace before calculating
        # their MK subtotal. This makes every displayed equation add up exactly.
        for rc in row['rcs']:
            rc['score']=_round2(rc['score'])
            rc['weight_percent']=_round2(rc['weight']*100)
            rc['contribution']=_round2(rc['contribution'])
        row['mk_cpl_score']=_round2(sum(
            (rc['contribution'] for rc in row['rcs']),Decimal('0')
        ))
        value,weighted_rows=sum_weighted_course_contributions([row],denominator)
        weighted=weighted_rows[0] if weighted_rows else {
            **row,'course_factor':Decimal('0'),'final_contribution':Decimal('0')
        }
        weighted['weight_total']=denominator
        weighted['weight_total_percent']=_round2(denominator*100)
        weighted['raw_course_weight_percent']=_round2(weighted['raw_course_weight']*100)
        weighted['course_factor_percent']=_round2(weighted['course_factor']*100)
        # Pembagi setara faktor MK, supaya UI bisa menulis "nilai MK ÷ pembagi"
        # tanpa menampilkan pecahan bobot mentah ÷ total bobot.
        weighted['course_divisor']=(_round2(1/weighted['course_factor'])
            if weighted['course_factor'] else Decimal('0'))
        # Metode poin: nilai MK dibagi 100, dikali paket poin MK pada CPL ini.
        paket=poin_mk.get((cpl.id,row['run'].class_ref.curriculum_course_id),Decimal('0'))
        # Nilai penuh dipakai untuk perhitungan; pembulatan hanya untuk tampilan,
        # supaya penjumlahan paket tidak melenceng dari anggaran CPL.
        # Paket dibulatkan lebih dulu, lalu poin dihitung dari angka bulat itu,
        # sehingga persamaan di layar "nilai/100 x paket = poin" selalu klop.
        weighted['course_points']=_round2(paket)
        # Metode II: tiap CPMK memegang POIN, bukan persen. Poin CPMK = porsi
        # bobotnya terhadap paket MK, lalu poin diraih = nilai/100 x poin CPMK.
        # Σ poin CPMK inilah kontribusi MK ke CPL tersebut.
        paket_int=int(weighted['course_points'])
        tepat=[(i,paket_int*rc['weight']) for i,rc in enumerate(row['rcs'])]
        bulat={i:int(v) for i,v in tepat}
        kurang=paket_int-sum(bulat.values())
        # Sisa pembulatan ke CPMK berpecahan terbesar, supaya Σ poin CPMK
        # tetap sama persis dengan paket MK dan semuanya bilangan bulat.
        urut=sorted(tepat,key=lambda x:(-(x[1]-int(x[1])),x[0]))
        for k in range(kurang):bulat[urut[k%len(urut)][0]]+=1
        # Tidak boleh ada CPMK berpoin 0: mahasiswa mengerjakannya, jadi harus
        # menyumbang. Poin diambil dari CPMK terbesar selama paket mencukupi.
        if paket_int>=len(bulat):
            besar=sorted(bulat,key=lambda i:-bulat[i])
            for i in list(bulat):
                if bulat[i]==0:
                    for j in besar:
                        if bulat[j]>1:bulat[j]-=1;bulat[i]+=1;break
        for i,rc in enumerate(row['rcs']):
            rc['points']=Decimal(bulat[i])
            rc['earned']=_round2(rc['score']/Decimal('100')*rc['points'])
        weighted['earned_points']=_round2(sum(
            (rc['earned'] for rc in row['rcs']),Decimal('0')))
        weighted['final_contribution']=weighted['earned_points']
        weighted['below_threshold']=row['mk_cpl_score']<=MK_PASS_THRESHOLD
        group=grouped.setdefault(cpl.id,{
            'id':cpl.id,'code':cpl.code,'statement':cpl.statement,
            'value':Decimal('0'),'courses':[],'mapping_versions':set(),
        })
        group['courses'].append(weighted)
        group['mapping_versions'].add(row['mapping_version'])

    # MK in the CPL's frozen mapping without a Completed result for this
    # student yet. They stay out of the divisor instead of counting as zero.
    measured_courses={
        (group['id'],course['run'].class_ref.curriculum_course_id)
        for group in grouped.values() for course in group['courses']
    }
    pending_by_cpl={}
    for course_map in (CourseCplMap.objects
        .filter(cpl_id__in=list(grouped),status='Approved')
        .select_related('curriculum_course__course')
        .order_by('curriculum_course__course__code')):
        group=grouped[course_map.cpl_id]
        if course_map.version not in group['mapping_versions']:continue
        if (course_map.cpl_id,course_map.curriculum_course_id) in measured_courses:continue
        factor=course_map.contribution/weight_cache[(course_map.cpl_id,course_map.version)]
        pending_by_cpl.setdefault(course_map.cpl_id,[]).append({
            'course':course_map.curriculum_course.course,
            'raw_course_weight':course_map.contribution,
            'course_factor':factor,
            'course_factor_percent':_round2(factor*100),
        })

    groups=[]
    for group in sorted(grouped.values(),key=lambda item:item['code']):
        group['courses'].sort(key=lambda item:(item['course'].code,item['period'].code))
        points=[course['earned_points'] for course in group['courses']]
        paket_terukur=sum((c['course_points'] for c in group['courses']),Decimal('0'))
        diperoleh=sum(points,Decimal('0'))
        paket_penuh=sum((
            _round2(nilai) for (cpl_id,_),nilai in poin_mk.items() if cpl_id==group['id']
        ),Decimal('0'))
        if paket_terukur<=0:continue
        # MK yang belum diambil tidak menaikkan pembagi: dibagi paket terukur,
        # bukan paket penuh CPL. Cakupan melaporkan selisihnya.
        value=_round2(diperoleh/paket_terukur*Decimal('100'))
        coverage=_round2(paket_terukur/paket_penuh*100) if paket_penuh else Decimal('0')
        group['cpl_points']=_round2(paket_penuh)
        group['measured_points']=_round2(paket_terukur)
        group['value']=value
        group['points_total']=sum(points,Decimal('0'))
        group['coverage_percent']=coverage
        group['pending_courses']=pending_by_cpl.get(group['id'],[])
        if coverage<100:
            pending=', '.join(item['course'].code for item in group['pending_courses'])
            warnings.append(
                f"{group['code']} baru terukur {coverage}% bobot MK"
                +(f" ({pending} belum keluar)" if pending else '')
                +f"; nilai CPL = {group['points_total']} ÷ {coverage}%."
            )
        if group['value']>100:
            warnings.append(f"{group['code']} melebihi skala 100; periksa total bobot RC dan MK.")
        del group['mapping_versions']
        groups.append(group)
    average=(sum((group['value'] for group in groups),Decimal('0'))/len(groups)
        if groups else Decimal('0'))
    return {
        'groups':groups,
        'average':_round2(average),
        'run_count':len(runs),
        'warnings':warnings,
    }


def annotate_cpl_thresholds(profile):
    """Mark each CPL against its individual threshold (Dosen Wali decision D09).

    Formulas stay untouched; this only reads the threshold already frozen in the
    newest CPL snapshot (Achievement.target), or the imported dataset threshold.
    Without a snapshot, the latest CPL target of that CPL is used. A CPL with no
    known threshold is left unmarked rather than guessed.
    """
    dataset=profile.get('dataset') if profile.get('imported') else None
    below=[]
    for group in profile['groups']:
        threshold=None
        if dataset is not None:
            threshold=dataset.threshold
        else:
            snapshots=[course['cpl_snapshot'] for course in group.get('courses',[]) if course.get('cpl_snapshot')]
            if snapshots:
                threshold=max(snapshots,key=lambda a:(a.run.completed_at,a.id)).target
            else:
                cpl_id=group.get('id') or getattr(group.get('cpl'),'id',None)
                target=(OutcomeTarget.objects.filter(cpl_id=cpl_id,cpmk__isnull=True)
                    .order_by('-period__starts_on','-set_at').first()) if cpl_id else None
                threshold=target.threshold if target else None
        group['threshold']=threshold
        group['below_threshold']=threshold is not None and group['value']<threshold
        if group['below_threshold']:below.append(group)
    profile['below_groups']=below
    profile['threshold_known']=all(group['threshold'] is not None for group in profile['groups'])
    return profile


def student_attention(student):
    """Short CPL status for lists: measured?, CPL below threshold, lowest value."""
    profile=annotate_cpl_thresholds(build_imported_student_profile(student) or build_student_cpl_profile(student))
    groups=profile['groups']
    return {
        'measured':bool(groups),
        'below':[group['code'] for group in profile['below_groups']],
        'lowest':min(groups,key=lambda group:group['value']) if groups else None,
        'threshold_known':profile['threshold_known'],
    }


def aggregate_student_cpl_measurements(achievements):
    """Collapse course-level CPL results to one row per student and CPL.

    The authoritative Achievement rows have grain ``student x class x CPL``.
    A program/cohort radar must not count the same student once for every
    course. This query first calculates the weighted student CPL score across
    the selected courses, then leaves cohort attainment to a second GROUP BY
    over the returned (already unique) student rows.

    The MK weights are normalized by the measured weight. Therefore a
    single-semester filter remains on a 0..100 scale even when that semester
    covers only part of the curriculum's total CPL weight.
    """
    course_weight=(CourseCplMap.objects
        .filter(
            curriculum_course_id=OuterRef('run__class_ref__curriculum_course_id'),
            cpl_id=OuterRef('target_ref__cpl_id'),
            status='Approved',
        )
        .order_by('-version')
        .values('contribution')[:1])
    weighted_score=ExpressionWrapper(
        F('value')*F('course_weight'),
        output_field=DecimalField(max_digits=38,decimal_places=16),
    )
    weighted_threshold=ExpressionWrapper(
        F('target_ref__threshold')*F('course_weight'),
        output_field=DecimalField(max_digits=38,decimal_places=16),
    )
    weighted_target=ExpressionWrapper(
        F('target_ref__target_percent')*F('course_weight'),
        output_field=DecimalField(max_digits=38,decimal_places=16),
    )
    rows=(achievements
        .filter(scope='Student',target_ref__cpl__isnull=False)
        .annotate(course_weight=Subquery(
            course_weight,
            output_field=DecimalField(max_digits=20,decimal_places=8),
        ))
        .exclude(course_weight__isnull=True)
        .values(
            'student_id',
            'target_ref__cpl_id','target_ref__cpl__code','target_ref__cpl__statement',
            'run__class_ref__curriculum_course__curriculum_id',
            'run__class_ref__curriculum_course__curriculum__code',
            'run__class_ref__cohort_id','run__class_ref__cohort__entry_year',
        )
        .annotate(
            weighted_score=Sum(weighted_score),
            weighted_threshold=Sum(weighted_threshold),
            weighted_target=Sum(weighted_target),
            measured_weight=Sum('course_weight'),
            course_count=Count(
                'run__class_ref__curriculum_course_id',distinct=True,
            ),
            period_count=Count('run__class_ref__period_id',distinct=True),
        )
        .order_by(
            'run__class_ref__curriculum_course__curriculum__code',
            'run__class_ref__cohort__entry_year','target_ref__cpl__code','student_id',
        ))
    result=[]
    for row in rows:
        measured=row['measured_weight']
        if not measured:
            continue
        row['score']=row['weighted_score']/measured
        row['threshold']=row['weighted_threshold']/measured
        row['target_percent']=row['weighted_target']/measured
        row['attained']=row['score']>=row['threshold']
        result.append(row)
    return result


def imported_dashboard_snapshot(dataset, *, period_id='', course_id='', cumulative=False,
                                student_id='', semester=None, accumulate_semester=False,
                                student_ids=None):
    """Aggregate one historical workbook dataset without inventing CPMK data.

    Grain and formula:
      source = one final course mark × one raw MK→CPL weight
      raw CPL points = Σ(mark / 100 × raw weight)
      student CPL = raw CPL points / package taken × 100
      cohort CPL = Σ(raw CPL points) / Σ(package taken) × 100
      mapping coverage = Σ(package taken) / (students × all mapped package)

    A course absent from the transcript is "not taken", not a zero mark. This
    is essential for elective/early courses such as JK and MEP.

    In cumulative mode a repeated course keeps the newest offering for each
    student/CPL, matching the normal OBE profile's repeated-course rule.
    """
    maps = (ImportedCourseCplMap.objects.filter(dataset=dataset)
        .select_related(
            'cpl','class_ref__period','class_ref__curriculum_course__course',
        ))
    sources = (ImportedCplSource.objects.filter(measurement__dataset=dataset)
        .select_related(
            'measurement__student__user','measurement__cpl','measurement__period',
            'course_result__class_ref__period',
            'course_result__class_ref__curriculum_course__course',
            'course_map',
        ))
    # Semester menggantikan periode saat dipilih: workbook memakai sheet per
    # semester (Mhs-SmtN), dan versi akumulasinya (Akm-SmtN) mencakup semester
    # 1..N. Jangan memakai CurriculumCourse.semester di sini. Satu kode MK
    # dapat muncul pada lebih dari satu offering (mis. MEP/JK), sedangkan
    # kolom itu hanya menyimpan satu nilai per kode MK. Semester yang benar
    # adalah semester dari periode kelas relatif terhadap angkatan dataset.
    if semester:
        class_period_ids = set(
            ImportedCourseResult.objects.filter(dataset=dataset)
            .values_list('class_ref__period_id', flat=True)
        )
        period_rows = Period.objects.filter(id__in=class_period_ids)
        selected_period_ids = [
            period.id for period in period_rows
            if (
                (imported_semester_for_period(period, dataset.cohort.entry_year) <= semester)
                if accumulate_semester else
                (imported_semester_for_period(period, dataset.cohort.entry_year) == semester)
            )
        ]
        maps=maps.filter(class_ref__period_id__in=selected_period_ids)
        sources=sources.filter(
            course_result__class_ref__period_id__in=selected_period_ids)
    elif not cumulative and period_id:
        maps=maps.filter(class_ref__period_id=period_id)
        sources=sources.filter(measurement__period_id=period_id)
    if course_id:
        maps=maps.filter(class_ref__curriculum_course__course_id=course_id)
        sources=sources.filter(
            course_result__class_ref__curriculum_course__course_id=course_id,
        )
    if student_id:
        sources=sources.filter(measurement__student_id=student_id)
    # Cakupan akses (H01): None berarti seluruh dataset boleh dilihat.
    if student_ids is not None:
        sources=sources.filter(measurement__student_id__in=student_ids)

    map_rows=list(maps)
    source_rows=list(sources)
    if cumulative or (semester and accumulate_semester):
        # Newest period wins for a retaken course. This avoids counting MEP/JK
        # twice merely because they appear in two semester sheets.
        latest={}
        for source in sorted(
            source_rows,
            key=lambda item:(
                item.course_result.class_ref.period.ends_on,
                item.course_result.source_row,item.id,
            ),
        ):
            key=(
                source.measurement.student_id,source.measurement.cpl_id,
                source.course_result.class_ref.curriculum_course.course_id,
            )
            latest[key]=source
        source_rows=list(latest.values())

        latest_maps={}
        for item in sorted(map_rows,key=lambda row:(row.class_ref.period.ends_on,row.id)):
            key=(item.cpl_id,item.class_ref.curriculum_course.course_id)
            latest_maps[key]=item
        map_rows=list(latest_maps.values())

    # A mapping is repeated for every parallel class. Expected curriculum
    # weight counts its source sheet/course once, not once per class.
    unique_maps={}
    for item in map_rows:
        key=(item.cpl_id,item.class_ref.period_id,item.source_sheet,
             item.class_ref.curriculum_course.course_id)
        unique_maps[key]=item
    expected_by_cpl={}
    expected_by_course={}
    for item in unique_maps.values():
        expected_by_cpl[item.cpl_id]=expected_by_cpl.get(item.cpl_id,Decimal('0'))+item.raw_weight
        course_key=(item.cpl_id,item.class_ref.curriculum_course.course_id)
        expected_by_course[course_key]=(expected_by_course.get(course_key,Decimal('0'))
                                        +item.raw_weight)

    per_student={}
    per_course={}
    for source in source_rows:
        measurement=source.measurement
        result=source.course_result
        course=result.class_ref.curriculum_course.course
        weight=source.course_map.raw_weight
        key=(measurement.student_id,measurement.cpl_id)
        group=per_student.setdefault(key,{
            'student_id':measurement.student_id,'nim':measurement.student.nim,
            'name':measurement.student.user.name,'cpl':measurement.cpl,
            'weighted':Decimal('0'),'measured':Decimal('0'),'source_count':0,
        })
        group['weighted']+=result.final_score*weight
        group['measured']+=weight
        group['source_count']+=1
        course_key=(measurement.cpl_id,course.id)
        detail=per_course.setdefault(course_key,{
            'cpl_id':measurement.cpl_id,'course':course,
            'weighted':Decimal('0'),'measured':Decimal('0'),
            'students':set(),'passed_students':set(),'observations':0,
        })
        detail['weighted']+=result.final_score*weight
        detail['measured']+=weight
        detail['students'].add(measurement.student_id)
        if result.final_score>=dataset.threshold:
            detail['passed_students'].add(measurement.student_id)
        detail['observations']+=1

    by_cpl={}
    student_rows=[]
    for group in per_student.values():
        if not group['measured']:
            continue
        expected=expected_by_cpl.get(group['cpl'].id,group['measured'])
        raw_points=group['weighted']/Decimal('100')
        score=group['weighted']/group['measured']
        coverage=group['measured']/expected*Decimal('100') if expected else Decimal('0')
        attained=score>=dataset.threshold
        group.update(
            raw_points=raw_points,score=score,coverage=coverage,
            attained=attained,expected=expected,
        )
        student_rows.append(group)
        aggregate=by_cpl.setdefault(group['cpl'].id,{
            'cpl':group['cpl'],'weighted':Decimal('0'),'measured':Decimal('0'),
            'coverage_weight':Decimal('0'),'valid':0,'attained':0,
            'source_count':0,
        })
        aggregate['weighted']+=group['weighted']
        aggregate['measured']+=group['measured']
        aggregate['coverage_weight']+=group['measured']
        aggregate['valid']+=1
        aggregate['attained']+=int(attained)
        aggregate['source_count']+=group['source_count']

    courses_by_cpl={}
    for (cpl_id,_), detail in per_course.items():
        aggregate=by_cpl.get(cpl_id)
        if not aggregate or not detail['measured']:
            continue
        expected=expected_by_cpl[cpl_id]
        valid=aggregate['valid']
        average=detail['weighted']/detail['measured']
        raw_weight=expected_by_course[(cpl_id,detail['course'].id)]
        max_bobot=detail['measured']/Decimal(valid)
        nilai_bobot=detail['weighted']/(Decimal(valid)*Decimal('100'))
        minimal=max_bobot*dataset.threshold/Decimal('100')
        courses_by_cpl.setdefault(cpl_id,[]).append({
            'cc_id':'','cpl_id':cpl_id,'code':detail['course'].code,
            'name':detail['course'].name,
            'minimal':_round2(minimal),
            'average':_round2(average),'lo':None,'hi':None,
            'nilai_bobot':_round2(nilai_bobot),'max_bobot':_round2(max_bobot),
            'raw_weight':_round2(raw_weight),
            'attained':len(detail['passed_students']),
            'valid':len(detail['students']),
            'class_count':detail['observations'],
            'below_threshold':nilai_bobot<minimal,
        })

    radar_points=[]
    for cpl_id,aggregate in sorted(by_cpl.items(),key=lambda item:item[1]['cpl'].code):
        valid=aggregate['valid'];expected=expected_by_cpl[cpl_id]
        if not valid or not aggregate['measured']:
            continue
        value=aggregate['weighted']/aggregate['measured']
        max_bobot=aggregate['measured']/Decimal(valid)
        nilai_bobot=aggregate['weighted']/(Decimal(valid)*Decimal('100'))
        coverage=aggregate['measured']/(Decimal(valid)*expected)*Decimal('100')
        attainment=Decimal(aggregate['attained'])/Decimal(valid)*Decimal('100')
        courses=sorted(courses_by_cpl.get(cpl_id,[]),key=lambda row:row['code'])
        cohort_target=(round(float(dataset.target_percent),2)
                       if dataset.target_percent is not None else None)
        radar_points.append({
            'code':aggregate['cpl'].code,'statement':aggregate['cpl'].statement,
            'value':round(float(value),2),'target':round(float(dataset.threshold),2),
            'difference':round(float(value-dataset.threshold),2),
            'achieved':value>=dataset.threshold,
            'status_label':'Tercapai' if value>=dataset.threshold else 'Perlu perhatian',
            'attainment_percent':round(float(attainment),2),
            'cohort_target':cohort_target,
            'cohort_achieved':(
                attainment>=dataset.target_percent
                if dataset.target_percent is not None else None
            ),
            'class_count':len({
                (source.course_result.class_ref_id) for source in source_rows
                if source.measurement.cpl_id==cpl_id
            }),
            'period_count':len({
                source.measurement.period_id for source in source_rows
                if source.measurement.cpl_id==cpl_id
            }),
            'sample_count':valid,'courses':courses,
            'nilai_bobot':round(float(nilai_bobot),2),
            'max_bobot':round(float(max_bobot),2),
            'coverage_percent':round(float(coverage),2),
            'mk_measured':len(courses),
            'mk_total':len({item.class_ref.curriculum_course.course_id for item in unique_maps.values() if item.cpl_id==cpl_id}),
            'attained':aggregate['attained'],
        })
    return {
        'radar_points':radar_points,
        'student_rows':student_rows,
        'source_rows':source_rows,
        'expected_by_cpl':expected_by_cpl,
    }


def build_imported_student_profile(student, until_semester=None):
    """Build a cumulative student profile from final-MK historical facts."""
    dataset=(ImportedDataset.objects.filter(
        cohort=student.cohort,status='Active',
        id__in=ImportedCourseResult.objects.filter(student=student).values('dataset_id'),
    ).order_by('-imported_at').first())
    if dataset is None:
        return None
    if until_semester:
        snapshot=imported_dashboard_snapshot(dataset,cumulative=True,semester=until_semester,
                                             accumulate_semester=True,student_id=student.id)
    else:
        snapshot=imported_dashboard_snapshot(dataset,cumulative=True,student_id=student.id)
    groups=[]
    for point in snapshot['radar_points']:
        cpl=Cpl.objects.get(curriculum=dataset.curriculum,code=point['code'],version=1)
        expected=snapshot['expected_by_cpl'][cpl.id]
        sources=[item for item in snapshot['source_rows'] if item.measurement.cpl_id==cpl.id]
        student_group=next(
            row for row in snapshot['student_rows']
            if row['student_id']==student.id and row['cpl'].id==cpl.id
        )
        measured=student_group['measured']
        courses=[]
        for source in sorted(sources,key=lambda item:(
            item.course_result.class_ref.curriculum_course.course.code,
            item.course_result.class_ref.period.starts_on,
        )):
            result=source.course_result
            factor=source.course_map.raw_weight/measured
            raw_course_point=(result.final_score/Decimal('100')
                              *source.course_map.raw_weight)
            courses.append({
                'course':result.class_ref.curriculum_course.course,
                'period':result.class_ref.period,
                'final_course_score':result.final_score,
                'mk_cpl_score':result.final_score,
                'course_factor':factor,
                'course_factor_percent':_round2(factor*Decimal('100')),
                'raw_course_weight':source.course_map.raw_weight,
                'weight_total':measured,
                'final_contribution':_round2(raw_course_point),
                'below_threshold':result.final_score<=dataset.threshold,
                'rcs':[],
            })
        groups.append({
            'cpl':cpl,'code':cpl.code,'statement':cpl.statement,
            'value':Decimal(str(point['value'])),'points_total':Decimal(str(point['nilai_bobot'])),
            'package_total':Decimal(str(point['max_bobot'])),
            'coverage_percent':Decimal(str(point['coverage_percent'])),'courses':courses,
            'pending_courses':[],
        })
    average=(sum((group['value'] for group in groups),Decimal('0'))/len(groups)
        if groups else Decimal('0'))
    return {
        'groups':groups,'average':_round2(average),
        'run_count':len({item.measurement.period_id for item in snapshot['source_rows']}),
        'warnings':['Sumber historis tidak memuat KRS. MK yang tidak muncul diperlakukan tidak diambil, bukan nilai nol. Rincian CPMK/assessment/rubrik juga tidak tersedia.'],
        'imported':True,'dataset':dataset,
    }
