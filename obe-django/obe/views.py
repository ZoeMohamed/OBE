import csv
from datetime import date
from decimal import Decimal
from pathlib import Path
from django.apps import apps
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Avg, Count, F, Max, Min, OuterRef, Q, Subquery, Sum
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import *
from .permissions import class_pages_for, classes_for, achievements_for, domain_user, privileged, require_role, role_codes, role_programs, students_for
from .services import (
    MK_PASS_THRESHOLD, aggregate_student_cpl_measurements, build_imported_student_profile,
    annotate_cpl_thresholds, build_student_cpl_profile, calculate_class, student_attention, student_semesters, release_class_scores, return_rps, submit_and_verify_rps, submit_rps, verify_rps,
    imported_dashboard_snapshot, imported_semester_for_period,
)
from .dosen_import import (
    build_rps_template, build_score_template, import_rps_workbook, import_score_workbook,
    latest_rps, verified_rps,
)


def _is_matrix(request):
    """Return whether the current analysis page is the student matrix."""
    match=getattr(request,'resolver_match',None)
    return bool(match and match.url_name=='matrix')


def _with_availability(objects, ids):
    ready=set(ids)
    return [{'obj':item,'available':item.pk in ready} for item in objects]


def _classes_in_source(all_classes, source, dataset_by_id):
    """Kelas yang benar-benar dimiliki sumber data yang sedang dipilih.

    Dipakai untuk menandai opsi filter: satu workbook hanya memuat satu
    angkatan, jadi angkatan lain harus terbaca 'kosong' sebelum diklik.
    """
    # Kelas hasil impor workbook hidup pada tabel ClassSection yang sama agar
    # relasinya tetap dapat ditelusuri. Kelas itu bukan sumber "CPMK
    # terverifikasi", jadi jangan ikut masuk ketika pengguna memilih engine
    # resmi. Tanpa pemisahan ini jumlah kelas/filter official untuk COH3 bisa
    # tercampur dengan 126 kelas hasil impor Excel.
    official_classes=all_classes.exclude(
        id__in=ImportedCourseResult.objects.values('class_ref_id'))
    if source.startswith('official:'):
        return official_classes.filter(
            curriculum_course__curriculum_id=source.split(':',1)[1])
    if source=='official':
        return official_classes
    dataset=dataset_by_id.get(source)
    if dataset is None:return all_classes
    return all_classes.filter(
        id__in=ImportedCourseResult.objects.filter(dataset=dataset).values('class_ref_id'))


def _cohort_required_context(request, all_classes, selected, data_sources,
                             source_classes=None):
    """Keep analysis pages empty until the user chooses an entry cohort."""
    # Ketersediaan dihitung terhadap sumber data terpilih, bukan seluruh kelas
    # yang boleh dilihat: memilih angkatan di luar sumber hanya memberi layar
    # kosong, jadi opsinya harus ditandai lebih dulu.
    scope_classes=all_classes if source_classes is None else source_classes
    curriculum_options=_with_availability(
        Curriculum.objects.filter(
            id__in=all_classes.values('curriculum_course__curriculum_id')
        ).order_by('-version','code'),
        scope_classes.values_list('curriculum_course__curriculum_id',flat=True),
    )
    period_options=_with_availability(
        Period.objects.filter(id__in=all_classes.values('period_id')).order_by('-starts_on'),
        scope_classes.values_list('period_id',flat=True),
    )
    cohort_options=_with_availability(
        Cohort.objects.filter(id__in=all_classes.values('cohort_id'))
            .select_related('program').order_by('-entry_year'),
        scope_classes.values_list('cohort_id',flat=True),
    )
    course_options=_with_availability(
        Course.objects.filter(
            id__in=all_classes.values('curriculum_course__course_id')
        ).order_by('code'),
        scope_classes.values_list('curriculum_course__course_id',flat=True),
    )
    tersedia=list(Cohort.objects.filter(id__in=scope_classes.values('cohort_id'))
        .order_by('entry_year').values_list('entry_year',flat=True))
    return {
        'rows':[],'page':Paginator([],50).get_page(1),'breakdown':[],
        'class_count':0,'empty_reason':'cohort_required',
        'empty_hint':('Pilih angkatan terlebih dahulu untuk menampilkan data CPL. '
            +('Sumber data ini memuat angkatan '
              +', '.join(str(year) for year in tersedia)+'.' if tersedia
              else 'Sumber data ini belum punya kelas sama sekali.')),
        'period_count':0,'is_cross_period':False,'count':0,'gaps':0,
        'radar_points':[],'radar_gaps':0,'radar_average':0,
        'radar_observations':0,
        'radar_data':{
            'labels':[],'values':[],'ceiling':[],'minimum':[],
            'normalized':[],'rawPoints':[],'packages':[],'coverage':[],
            'thresholds':[],'attainment':[],'cohortTargets':[],
            'isImported':False,'max':100,
        },
        'radar_max':100,'radar_average_coverage':0,'radar_average_bobot':0,
        'achievement_qs':Achievement.objects.none(),'course_factor':{},
        'selected':selected,'curriculums':curriculum_options,
        'periods':period_options,'cohorts':cohort_options,
        'courses':course_options,'semester_options':[],
        'data_sources':data_sources,'active_dataset':None,
        'cumulative_from':'','cumulative_to':'','selected_course':None,
        'selected_cohort':None,'requires_cohort':True,
        'is_privileged_dashboard':privileged(request.user),
        'data_mode':'Pilih angkatan terlebih dahulu untuk membaca capaian CPL',
    }


def _imported_cpl_context(request, all_classes, selected, dataset, data_sources):
    """Dashboard projection for a validated historical workbook dataset."""
    imported_classes=(all_classes.filter(
        id__in=ImportedCourseResult.objects.filter(dataset=dataset).values('class_ref_id'),
    ).distinct())
    # Semester adalah kendali waktu penuh. Jangan sisakan periode default di
    # state server karena periode tersembunyi itu akan memotong hasil semester
    # dan membuat MK yang sebenarnya ada terbaca kosong.
    if selected['semester'].isdigit():
        selected['period']=''
    elif selected['mode']=='period' and not selected['period']:
        # Mode "Per periode" tidak boleh diam-diam menggabungkan seluruh
        # periode. Nilai kosong (termasuk ?period=) selalu berarti periode
        # terbaru yang benar-benar tersedia pada dataset ini.
        selected['period']=(imported_classes.order_by('-period__starts_on')
            .values_list('period_id',flat=True).first() or '')
    if selected['mode']=='cumulative':
        selected['period']=''

    # Periode workbook diubah menjadi semester relatif terhadap tahun masuk
    # angkatan. Daftar ini dipakai bersama oleh agregasi dan metadata layar
    # (jumlah kelas, periode, serta ketersediaan MK), sehingga semuanya membaca
    # subset yang sama.
    semester_period_ids=None
    if selected['semester'].isdigit():
        semester=int(selected['semester'])
        semester_period_ids=[]
        for period in Period.objects.filter(
            id__in=imported_classes.values('period_id')):
            nomor=imported_semester_for_period(period,dataset.cohort.entry_year)
            if nomor is not None and (
                nomor<=semester if selected['akm'] else nomor==semester
            ):
                semester_period_ids.append(period.id)

    filtered_classes=imported_classes
    dataset_matches=True
    if selected['curriculum']:
        dataset_matches=dataset_matches and selected['curriculum']==dataset.curriculum_id
        filtered_classes=filtered_classes.filter(curriculum_course__curriculum_id=selected['curriculum'])
    if selected['cohort']:
        dataset_matches=dataset_matches and selected['cohort']==dataset.cohort_id
        filtered_classes=filtered_classes.filter(cohort_id=selected['cohort'])
    if selected['course']:
        filtered_classes=filtered_classes.filter(curriculum_course__course_id=selected['course'])
    if semester_period_ids is not None:
        filtered_classes=filtered_classes.filter(period_id__in=semester_period_ids)
    elif selected['mode']=='period' and selected['period']:
        filtered_classes=filtered_classes.filter(period_id=selected['period'])

    # H01: hanya superuser serta Kaprodi/GPM program dataset ini yang melihat
    # seluruh mahasiswa. Peran lain (mahasiswa, dosen, wali) dibatasi ke
    # mahasiswa dalam cakupannya, termasuk agregat radar.
    scoped_student_ids=None
    if not (request.user.is_superuser or dataset.cohort.program_id in set(
            role_programs(request.user,['KAPRODI','GPM']))):
        scoped_student_ids=students_for(request.user).values('id')
    snapshot={'radar_points':[],'student_rows':[],'source_rows':[],'expected_by_cpl':{}}
    if dataset_matches and filtered_classes.exists():
        snapshot=imported_dashboard_snapshot(
            dataset, period_id=selected['period'], course_id=selected['course'],
            cumulative=selected['mode']=='cumulative',
            semester=int(selected['semester']) if selected['semester'].isdigit() else None,
            accumulate_semester=selected['akm'],
            student_ids=scoped_student_ids,
        )
    radar_points=snapshot['radar_points']

    breakdown=[]
    for point in radar_points:
        breakdown.append({
            'curriculum':dataset.curriculum.code,'cohort':dataset.cohort.entry_year,
            'cpl':point['code'],'value':point['attainment_percent'],
            'target':point['cohort_target'],'attained':point['attained'],
            'valid':point['sample_count'],'class_count':point['class_count'],
            'achieved':point['cohort_achieved'],
        })

    def available_from(field):
        qs=imported_classes
        if field!='curriculum' and selected['curriculum']:
            qs=qs.filter(curriculum_course__curriculum_id=selected['curriculum'])
        if field!='period' and selected['period']:
            qs=qs.filter(period_id=selected['period'])
        if field!='cohort' and selected['cohort']:
            qs=qs.filter(cohort_id=selected['cohort'])
        if field!='course' and selected['course']:
            qs=qs.filter(curriculum_course__course_id=selected['course'])
        if semester_period_ids is not None:
            qs=qs.filter(period_id__in=semester_period_ids)
        elif field!='period' and selected['mode']=='period' and selected['period']:
            qs=qs.filter(period_id=selected['period'])
        return qs

    curriculum_options=_with_availability(
        Curriculum.objects.filter(pk=dataset.curriculum_id),
        available_from('curriculum').values_list('curriculum_course__curriculum_id',flat=True),
    )
    period_options=_with_availability(
        Period.objects.filter(id__in=imported_classes.values('period_id')).order_by('-starts_on'),
        available_from('period').values_list('period_id',flat=True),
    )
    cohort_options=_with_availability(
        Cohort.objects.filter(pk=dataset.cohort_id).select_related('program'),
        available_from('cohort').values_list('cohort_id',flat=True),
    )
    course_options=_with_availability(
        Course.objects.filter(id__in=imported_classes.values('curriculum_course__course_id')).order_by('code'),
        available_from('course').values_list('curriculum_course__course_id',flat=True),
    )
    class_count=filtered_classes.distinct().count()
    radar_average=round(sum(p['value'] for p in radar_points)/len(radar_points),2) if radar_points else 0
    average_coverage=round(
        sum(p['coverage_percent'] for p in radar_points)/len(radar_points),2
    ) if radar_points else 0
    average_bobot=round(sum(p['nilai_bobot'] for p in radar_points)/len(radar_points),2) if radar_points else 0
    page=Paginator([],50).get_page(1)
    periods_in_scope=filtered_classes.values('period_id').distinct().count()
    cumulative_from=str(dataset.cohort.entry_year) if selected['mode']=='cumulative' else ''
    cumulative_to=(filtered_classes.order_by('-period__ends_on')
        .values_list('period__ends_on',flat=True).first())
    return {
        'rows':[],'page':page,'breakdown':breakdown,
        'class_count':class_count,
        'empty_reason':(
            '' if radar_points else 'no_class' if not class_count else 'no_run'
        ),
        # Layar kosong paling sering berarti filter keluar dari cakupan
        # workbook, bukan data hilang. Sebutkan cakupannya, jangan diam.
        'empty_hint':(
            (f'Sumber data {dataset.source_name} hanya memuat angkatan '
             f'{dataset.cohort.entry_year} · kurikulum {dataset.curriculum.code}. '
             'Ganti angkatan, atau pilih sumber data lain.') if not dataset_matches
            else 'Tidak ada nilai workbook pada kombinasi filter ini.' if not radar_points
            else ''
        ),
        'period_count':periods_in_scope,'is_cross_period':periods_in_scope>1,
        'count':0,'gaps':sum(point['cohort_achieved'] is False for point in radar_points),
        'radar_points':radar_points,
        'radar_gaps':sum(not point['achieved'] for point in radar_points),
        'radar_average':radar_average,
        'radar_observations':sum(point['sample_count'] for point in radar_points),
        'radar_data':{
            'labels':[p['code'] for p in radar_points],
            'values':[p['value'] for p in radar_points],
            'ceiling':[100 for p in radar_points],
            'minimum':[p['target'] for p in radar_points],
            'normalized':[p['value'] for p in radar_points],
            'rawPoints':[p['nilai_bobot'] for p in radar_points],
            'packages':[p['max_bobot'] for p in radar_points],
            'coverage':[p['coverage_percent'] for p in radar_points],
            'thresholds':[p['target'] for p in radar_points],
            'attainment':[p['attainment_percent'] for p in radar_points],
            'cohortTargets':[p['cohort_target'] for p in radar_points],
            'isImported':True,
            'max':100,
        },
        'radar_max':100,
        'radar_average_coverage':average_coverage,
        'radar_average_bobot':average_bobot,
        'achievement_qs':Achievement.objects.none(),'course_factor':{},
        # Pilihan semester HARUS dihitung dengan fungsi yang sama dengan yang
        # dipakai menyaring. CurriculumCourse.semester adalah sifat kode MK,
        # bukan offering, jadi memakainya di sini membuat dropdown menawarkan
        # semester yang tidak pernah cocok dengan filternya.
        'semester_options':sorted({
            n for n in (
                imported_semester_for_period(period, dataset.cohort.entry_year)
                for period in Period.objects.filter(
                    id__in=imported_classes.values('period_id'))
            ) if n
        }),
        'imported_snapshot':snapshot,'selected':selected,
        'curriculums':curriculum_options,'periods':period_options,
        'cohorts':cohort_options,'courses':course_options,
        'data_sources':data_sources,'active_dataset':dataset,
        'cumulative_from':cumulative_from,
        'cumulative_to':cumulative_to.strftime('%d %b %Y') if cumulative_to else '',
        'selected_course':Course.objects.filter(pk=selected['course']).first(),
        'selected_cohort':dataset.cohort if selected['scope']=='cohort' else None,
        'is_privileged_dashboard':privileged(request.user),
        'data_mode':'POIN mengikuti workbook; nilai CPL 0–100 = POIN ÷ PAKET MK yang diambil × 100; MK yang tidak diambil bukan nilai nol',
    }

# Konteks bersama dashboard radar dan halaman matriks: filter, agregasi,
# dan opsi dropdown dihitung sekali di sini.
def _cpl_context(request):
    all_classes=classes_for(request.user).select_related(
        'period','cohort','curriculum_course__curriculum','curriculum_course__course'
    )
    # Angkatan adalah konteks wajib. 'scope' hanya menentukan cara hasil
    # dikelompokkan setelah konteks angkatan dipilih.
    scope=request.GET.get('scope','cohort')
    if scope not in ('cohort','curriculum'):scope='cohort'
    mode=request.GET.get('mode','period')
    if mode not in ('period','cumulative'):mode='period'
    visible_dataset_ids=ImportedCourseResult.objects.filter(
        class_ref_id__in=all_classes.values('id'),
    ).values('dataset_id')
    visible_datasets=list(ImportedDataset.objects.filter(
        id__in=visible_dataset_ids,
    ).select_related('curriculum','cohort').order_by('-imported_at'))
    default_dataset=next((item for item in visible_datasets if item.status=='Active'),None)
    # Sumber data bisa dipilih: 'official' memakai snapshot CPMK dari mesin
    # kalkulasi, sedangkan id dataset memakai workbook impor. Keduanya tidak
    # pernah dicampur dalam satu layar -- satu request hanya satu sumber.
    selected_source=request.GET.get('source','').strip() or (
        default_dataset.id if default_dataset else 'official')
    dataset_by_id={item.id:item for item in visible_datasets}
    # Satu dropdown untuk semua dataset: tiap kurikulum mesin jadi pilihan
    # tersendiri ('official:<id>'), berdampingan dengan workbook impor. Dengan
    # begitu berganti dataset cukup satu langkah, bukan sumber lalu kurikulum.
    engine_curricula=list(Curriculum.objects.filter(
        id__in=all_classes.values('curriculum_course__curriculum_id'),
    ).order_by('code'))
    data_sources=[
        {'id':'official:'+item.id,'label':f'{item.code} · CPMK terverifikasi'}
        for item in engine_curricula
    ]+[
        {'id':item.id,'label':f'{item.source_name} · {item.cohort.entry_year}','status':item.status}
        for item in visible_datasets
    ]
    known={item['id'] for item in data_sources}|{'official'}
    if selected_source not in known:
        # Sumber tak dikenal kembali ke dataset aktif, bukan diam-diam pindah
        # rumus karena URL salah ketik.
        selected_source=(default_dataset.id if default_dataset else 'official')
    forced_curriculum=''
    if selected_source.startswith('official:'):
        forced_curriculum=selected_source.split(':',1)[1]
        scope='curriculum'
    semester=request.GET.get('semester','').strip()
    if not semester.isdigit() or int(semester)<1:
        semester=''
    selected={
        'scope':scope,'mode':mode,
        'source':selected_source,
        'curriculum':forced_curriculum or (
            request.GET.get('curriculum','').strip() if scope=='curriculum' else ''),
        # Angkatan adalah konteks wajib untuk seluruh analisis CPL, termasuk
        # saat pengguna memilih cara pengelompokan berdasarkan kurikulum.
        'cohort':request.GET.get('cohort','').strip(),
        # Dashboard dan matriks wajib memakai kontrak waktu yang sama. Periode
        # tetap tersedia di keduanya; ketika Semester dipilih, blok di bawah
        # akan mengosongkannya sehingga hanya ada satu kendali waktu aktif.
        'period':request.GET.get('period','').strip(),
        'period_enabled':True,
        'course':request.GET.get('course','').strip(),
        # Semester berlaku di matriks DAN di radar dashboard: keduanya membaca
        # kolom semester pada curriculum_course, jadi angka yang keluar sejalan.
        # 'akm' mengubah semester spesifik jadi kumulatif 1..N.
        'semester':semester,
        'akm':request.GET.get('akm','')=='1',
        'semester_enabled':True,
    }
    # "Kumulatif + Semester N" berarti semester 1 sampai N. Tanpa semester,
    # mode kumulatif berarti seluruh riwayat yang tersedia.
    if selected['mode']=='cumulative' and selected['semester']:
        selected['akm']=True
    source_classes=_classes_in_source(all_classes, selected_source, dataset_by_id)
    if not selected['cohort']:
        return _cohort_required_context(
            request, all_classes, selected, data_sources, source_classes)
    if selected_source!='official' and not selected_source.startswith('official:'):
        return _imported_cpl_context(
            request, all_classes, selected, dataset_by_id[selected_source], data_sources,
        )
    # Radar membandingkan CPL dalam satu konteks waktu. Saat pertama dibuka,
    # gunakan periode terbaru YANG SUDAH PUNYA snapshot Completed; periode
    # berjalan belum dihitung, jadi memilihnya hanya menampilkan halaman kosong.
    if mode=='period' and not selected['period'] and not selected['semester']:
        # Nilai periode kosong bukan "semua periode". Menggabungkan semuanya
        # di mode ini menghasilkan angka yang hampir sama dengan kumulatif,
        # tetapi berbeda saat ada MK ulang. Gunakan periode terbaru agar
        # dashboard dan matriks konsisten dan dapat dijelaskan.
        # Periode default dicari DALAM dataset yang sedang dipilih; kalau tidak,
        # berganti kurikulum akan mendarat di periode yang tidak dimilikinya.
        kandidat=source_classes.filter(
            id__in=CalculationRun.objects.filter(status='Completed').values('class_ref_id'))
        if selected['curriculum']:
            kandidat=kandidat.filter(curriculum_course__curriculum_id=selected['curriculum'])
        if selected['cohort']:
            kandidat=kandidat.filter(cohort_id=selected['cohort'])
        selected['period']=(kandidat.order_by('-period__starts_on')
            .values_list('period_id',flat=True).first() or '')

    # Dashboard selalu memakai snapshot Completed terbaru dari setiap kelas.
    latest_run=(CalculationRun.objects
        .filter(class_ref_id=OuterRef('pk'),status='Completed')
        .order_by('-completed_at','-id')
        .values('id')[:1])
    latest_run_ids=list(source_classes
        .annotate(latest_run_id=Subquery(latest_run))
        .exclude(latest_run_id__isnull=True)
        .values_list('latest_run_id',flat=True))

    filtered_classes=source_classes
    qs=(achievements_for(request.user)
        .filter(run_id__in=latest_run_ids)
        .select_related(
            'target_ref__cpl','target_ref__cpmk','target_ref__period',
            'run__class_ref__period','run__class_ref__cohort',
            'run__class_ref__curriculum_course__curriculum',
            'run__class_ref__curriculum_course__course','student'
        ))
    if selected['curriculum']:
        filtered_classes=filtered_classes.filter(curriculum_course__curriculum_id=selected['curriculum'])
        qs=qs.filter(run__class_ref__curriculum_course__curriculum_id=selected['curriculum'])
    if selected['cohort']:
        filtered_classes=filtered_classes.filter(cohort_id=selected['cohort'])
        qs=qs.filter(run__class_ref__cohort_id=selected['cohort'])
    # Satu MK spesifik: radar menyempit ke CPL yang disentuh MK tersebut saja.
    if selected['course']:
        filtered_classes=filtered_classes.filter(curriculum_course__course_id=selected['course'])
        qs=qs.filter(run__class_ref__curriculum_course__course_id=selected['course'])

    # Semester menyaring lewat kolom semester pada curriculum_course. Mode
    # akumulasi mencakup semester 1..N, mode spesifik hanya semester itu.
    if selected['semester'].isdigit():
        n=int(selected['semester'])
        # Semester MENGGANTIKAN periode, sama seperti jalur workbook. Dua
        # kendali waktu yang menumpuk hanya menghasilkan irisan kosong dan
        # membuat angka di layar tidak bisa dijelaskan.
        selected['period']=''
        if selected['akm']:
            filtered_classes=filtered_classes.filter(curriculum_course__semester__lte=n)
            qs=qs.filter(run__class_ref__curriculum_course__semester__lte=n)
        else:
            filtered_classes=filtered_classes.filter(curriculum_course__semester=n)
            qs=qs.filter(run__class_ref__curriculum_course__semester=n)

    # Mode kumulatif mengabaikan filter periode dan menggabungkan setiap
    # semester sejak angkatan itu masuk sampai hari ini.
    cohort_obj=Cohort.objects.filter(pk=selected['cohort']).first() if selected['cohort'] else None
    today=timezone.localdate()
    cumulative_from=cumulative_to=''
    if mode=='cumulative':
        selected['period']=''
        filtered_classes=filtered_classes.filter(period__starts_on__lte=today)
        qs=qs.filter(run__class_ref__period__starts_on__lte=today)
        if cohort_obj:
            mulai=date(cohort_obj.entry_year,1,1)
            filtered_classes=filtered_classes.filter(period__starts_on__gte=mulai)
            qs=qs.filter(run__class_ref__period__starts_on__gte=mulai)
            cumulative_from=str(cohort_obj.entry_year)
        else:
            cumulative_from='seluruh riwayat'
        cumulative_to=today.strftime('%d %b %Y')
    elif selected['period']:
        filtered_classes=filtered_classes.filter(period_id=selected['period'])
        qs=qs.filter(run__class_ref__period_id=selected['period'])

    is_privileged=privileged(request.user)
    # Trace table tetap memakai snapshot kelas bagi pengelola, tetapi radar
    # selalu diturunkan dari hasil individual agar mahasiswa yang sama tidak
    # dihitung ulang satu kali untuk setiap MK.
    trace_qs=qs.filter(scope='Class') if is_privileged else qs.filter(scope='Student')
    # Tabel traceability dipaginasi; hanya satu halaman yang di-load ke Python.
    rows_qs=trace_qs.order_by(
        'target_ref__period__starts_on','target_ref__cpl__code',
        'target_ref__cpmk__code','run__class_ref__curriculum_course__course__code'
    )
    page=Paginator(rows_qs,50).get_page(request.GET.get('page'))
    rows=page.object_list

    measurements=aggregate_student_cpl_measurements(qs)
    curriculum_ids={
        row['run__class_ref__curriculum_course__curriculum_id']
        for row in measurements
    }

    # Statistik jejak kelas hanya pelengkap UI. Pembilang/penyebut radar di
    # bawah tetap berasal dari grain unik student x CPL.
    class_stats={}
    for row in (qs.filter(scope='Class',target_ref__cpl__isnull=False)
        .values(
            'run__class_ref__curriculum_course__curriculum_id',
            'target_ref__cpl_id',
        )
        .annotate(
            class_count=Count('run__class_ref_id',distinct=True),
            period_count=Count('run__class_ref__period_id',distinct=True),
        )):
        class_stats[(
            row['run__class_ref__curriculum_course__curriculum_id'],
            row['target_ref__cpl_id'],
        )]=row

    radar_groups={}
    for row in measurements:
        key=(
            row['run__class_ref__curriculum_course__curriculum_id'],
            row['target_ref__cpl_id'],
        )
        group=radar_groups.setdefault(key,{
            'curriculum':row['run__class_ref__curriculum_course__curriculum__code'],
            'code':row['target_ref__cpl__code'],
            'statement':row['target_ref__cpl__statement'],
            'score_sum':Decimal('0'),'target_sum':Decimal('0'),
            'threshold_sum':Decimal('0'),'attained':0,'valid':0,
            'course_count':0,'period_count':0,
        })
        group['score_sum']+=row['score']
        group['target_sum']+=row['target_percent']
        group['threshold_sum']+=row['threshold']
        group['attained']+=int(row['attained'])
        group['valid']+=1
        group['course_count']=max(group['course_count'],row['course_count'])
        group['period_count']=max(group['period_count'],row['period_count'])

    # Faktor MK terhadap tiap CPL: bobot mentah MK dibagi total bobot MK yang
    # masuk ke CPL itu. Dipakai untuk mengubah nilai MK jadi NilaiBobot.
    weight_total={}
    for row in (CourseCplMap.objects.filter(status='Approved')
        .values('cpl_id','version').annotate(total=Sum('contribution'))):
        weight_total[(row['cpl_id'],row['version'])]=row['total']
    course_factor={}
    mk_total_per_cpl={}
    for item in CourseCplMap.objects.filter(status='Approved'):
        total=weight_total.get((item.cpl_id,item.version))
        if total:course_factor[(item.cpl_id,item.curriculum_course_id)]=item.contribution/total
        mk_total_per_cpl[item.cpl_id]=mk_total_per_cpl.get(item.cpl_id,0)+1

    # Berapa mahasiswa yang lulus per (CPL, MK); dipakai sebagai keterangan baris.
    passed={}
    for row in (qs.filter(scope='Class',target_ref__cpl__isnull=False)
        .values('target_ref__cpl_id','run__class_ref__curriculum_course_id')
        .annotate(valid=Sum('valid_count'),attained=Sum('attained_count'),
                  class_count=Count('run__class_ref_id',distinct=True))):
        passed[(row['target_ref__cpl_id'],row['run__class_ref__curriculum_course_id'])]=row

    # Rincian per mata kuliah memakai bentuk yang sama dengan halaman mahasiswa:
    # NilaiBobot = rata-rata nilai MK x faktor MK, MaxBobot = faktor MK x 100.
    courses_by_key={}
    for row in (qs.filter(scope='Student',target_ref__cpl__isnull=False)
        .values(
            'run__class_ref__curriculum_course__curriculum_id','target_ref__cpl_id',
            'run__class_ref__curriculum_course_id',
            'run__class_ref__curriculum_course__course__code',
            'run__class_ref__curriculum_course__course__name',
        )
        .annotate(score_sum=Sum('value'),samples=Count('id'),lo=Min('value'),hi=Max('value'))
        .order_by('run__class_ref__curriculum_course__course__code')):
        if not row['samples']:continue
        cc_id=row['run__class_ref__curriculum_course_id']
        factor=course_factor.get((row['target_ref__cpl_id'],cc_id))
        if factor is None:continue
        average=row['score_sum']/row['samples']
        stats=passed.get((row['target_ref__cpl_id'],cc_id),{})
        # Label merah pada rincian MK mengikuti catatan kebutuhan awal: nilai MK
        # di bawah/tepat 6 dari 10 perlu perhatian. Jangan memakai persentase
        # mahasiswa lulus di sini karena itu metrik cohort dengan satuan berbeda.
        lulus=stats.get('attained',0);total=stats.get('valid',0)
        below=average<=MK_PASS_THRESHOLD
        courses_by_key.setdefault((
            row['run__class_ref__curriculum_course__curriculum_id'],
            row['target_ref__cpl_id'],
        ),[]).append({
            'cc_id':cc_id,'cpl_id':row['target_ref__cpl_id'],
            'code':row['run__class_ref__curriculum_course__course__code'],
            'name':row['run__class_ref__curriculum_course__course__name'],
            'minimal':round(float(factor)*float(MK_PASS_THRESHOLD),2),
            'average':round(float(average),2),
            'lo':round(float(row['lo']),2),'hi':round(float(row['hi']),2),
            'nilai_bobot':round(float(average*factor),2),
            'max_bobot':round(float(factor*100),2),
            'attained':lulus,'valid':total or row['samples'],
            'class_count':stats.get('class_count',0),
            'below_threshold':below,
        })

    radar_points=[]
    for key,row in sorted(radar_groups.items(),key=lambda item:(
        item[1]['curriculum'],item[1]['code'],
    )):
        if not row['valid']:continue
        # Sama seperti radar mahasiswa: nilai CPL 0..100, dibandingkan ambang
        # kelulusan individu — bukan persentase mahasiswa yang lulus.
        value=float(row['score_sum']/row['valid'])
        target=float(row['threshold_sum']/row['valid'])
        cohort_target=float(row['target_sum']/row['valid'])
        attainment=float(row['attained'])*100/row['valid']
        stats=class_stats.get(key,{})
        mk_rows=courses_by_key.get(key,[])
        achieved=value>=target
        radar_points.append({
            'code':(
                f"{row['curriculum']} · {row['code']}"
                if len(curriculum_ids)>1 else row['code']
            ),
            'statement':row['statement'],
            'value':round(value,2),'target':round(target,2),
            'difference':round(value-target,2),'achieved':achieved,
            'status_label':'Tercapai' if achieved else 'Perlu perhatian',
            'attainment_percent':round(attainment,2),
            'cohort_target':round(cohort_target,2),
            'cohort_achieved':attainment>=cohort_target,
            'class_count':stats.get('class_count',row['course_count']),
            'period_count':stats.get('period_count',row['period_count']),
            'sample_count':row['valid'],
            'courses':mk_rows,
            # Sesuai tabel manual: CPL adalah SUM angka kontribusi MK yang
            # terlihat, bukan rata-rata kedua dan bukan nilai tersembunyi lain.
            'nilai_bobot':round(sum(mk['nilai_bobot'] for mk in mk_rows),2),
            # MaxBobot = total bobot MK yang SUDAH terukur. Nilainya < 100 bila
            # sebagian MK belum diambil pada konteks filter ini; pembagian ke
            # skala 0..100 tetap memakai bobot terukur, bukan menganggap MK yang
            # belum keluar bernilai nol.
            'max_bobot':round(sum(mk['max_bobot'] for mk in mk_rows),2),
            'mk_measured':len(mk_rows),
            'mk_total':mk_total_per_cpl.get(key[1],len(mk_rows)),
            'attained':row['attained'],
        })

    # Rincian kurikulum x angkatan x CPL memakai grain yang sama: setiap
    # mahasiswa hanya satu kali pada setiap CPL, berapa pun MK yang dipakai.
    breakdown=[]
    if is_privileged:
        class_breakdown={}
        for row in (qs.filter(scope='Class',target_ref__cpl__isnull=False)
            .values(
                'run__class_ref__curriculum_course__curriculum_id',
                'run__class_ref__cohort_id','target_ref__cpl_id',
            )
            .annotate(class_count=Count('run__class_ref_id',distinct=True))):
            class_breakdown[(
                row['run__class_ref__curriculum_course__curriculum_id'],
                row['run__class_ref__cohort_id'],row['target_ref__cpl_id'],
            )]=row['class_count']
        grouped={}
        for row in measurements:
            key=(
                row['run__class_ref__curriculum_course__curriculum_id'],
                row['run__class_ref__cohort_id'],row['target_ref__cpl_id'],
            )
            group=grouped.setdefault(key,{
                'curriculum':row['run__class_ref__curriculum_course__curriculum__code'],
                'cohort':row['run__class_ref__cohort__entry_year'],
                'cpl':row['target_ref__cpl__code'],
                'attained':0,'valid':0,'target_sum':Decimal('0'),
            })
            group['attained']+=int(row['attained'])
            group['valid']+=1
            group['target_sum']+=row['target_percent']
        for key,row in sorted(grouped.items(),key=lambda item:(
            item[1]['curriculum'],-item[1]['cohort'],item[1]['cpl'],
        )):
            if not row['valid']:continue
            value=float(row['attained'])*100/row['valid']
            target=float(row['target_sum']/row['valid'])
            breakdown.append({
                'curriculum':row['curriculum'],'cohort':row['cohort'],
                'cpl':row['cpl'],
                'value':round(value,2),'target':round(target,2),
                'attained':row['attained'],'valid':row['valid'],
                'class_count':class_breakdown.get(key,0),
                'achieved':value>=target,
            })

    # Semua pilihan tetap ditawarkan agar pengguna bisa berpindah konteks tanpa
    # mereset filter lain dulu. Yang tidak punya data pada kombinasi filter LAIN
    # yang sedang aktif hanya ditandai, bukan disembunyikan.
    def available_from(field):
        qs=source_classes
        if field!='curriculum' and selected['curriculum']:
            qs=qs.filter(curriculum_course__curriculum_id=selected['curriculum'])
        if field!='cohort' and selected['cohort']:
            qs=qs.filter(cohort_id=selected['cohort'])
        if field!='course' and selected['course']:
            qs=qs.filter(curriculum_course__course_id=selected['course'])
        # Ketersediaan opsi memakai rentang waktu yang sama dengan hasil radar.
        # Sebelumnya dropdown MK/periode masih membaca semua kelas, sehingga
        # opsi tampak tersedia tetapi menghasilkan layar kosong saat dipilih.
        if selected['semester'].isdigit():
            nomor=int(selected['semester'])
            if selected['akm']:
                qs=qs.filter(curriculum_course__semester__lte=nomor)
            else:
                qs=qs.filter(curriculum_course__semester=nomor)
        elif field!='period' and selected['mode']=='period' and selected['period']:
            qs=qs.filter(period_id=selected['period'])
        return qs
    curriculum_options=_with_availability(
        Curriculum.objects.filter(
            id__in=all_classes.values('curriculum_course__curriculum_id')
        ).order_by('-version','code'),
        available_from('curriculum').values_list('curriculum_course__curriculum_id',flat=True))
    period_options=_with_availability(
        Period.objects.filter(id__in=all_classes.values('period_id')).order_by('-starts_on'),
        available_from('period').values_list('period_id',flat=True))
    cohort_options=_with_availability(
        Cohort.objects.filter(id__in=all_classes.values('cohort_id'))
            .select_related('program').order_by('-entry_year'),
        available_from('cohort').values_list('cohort_id',flat=True))
    course_options=_with_availability(
        Course.objects.filter(
            id__in=all_classes.values('curriculum_course__course_id')
        ).order_by('code'),
        available_from('course').values_list('curriculum_course__course_id',flat=True))

    class_count=filtered_classes.distinct().count()
    # Bedakan "tidak ada kelas yang cocok" dari "ada kelas tapi belum dihitung";
    # dua-duanya tampil kosong tapi penyelesaiannya jauh berbeda.
    empty_reason=empty_hint=''
    if not radar_points:
        if not class_count:
            empty_reason='no_class'
            if selected['cohort']:
                cohort=Cohort.objects.filter(pk=selected['cohort']).first()
                # Periode yang disebut harus periode DALAM sumber data terpilih;
                # kalau dihitung dari semua kelas, angkatan yang sebenarnya ada
                # di kurikulum lain akan terbaca seolah salah pilih periode.
                codes=list(Period.objects
                    .filter(id__in=source_classes.filter(
                        cohort_id=selected['cohort']).values('period_id'))
                    .order_by('starts_on').values_list('code',flat=True))
                lain=list(Curriculum.objects.filter(
                    id__in=all_classes.filter(cohort_id=selected['cohort'])
                        .values('curriculum_course__curriculum_id'),
                ).order_by('code').values_list('code',flat=True))
                if cohort and codes:
                    empty_hint=(f'Angkatan {cohort.entry_year} hanya punya kelas di '
                        +', '.join(codes)+'.')
                elif cohort and lain:
                    # Angkatannya ada, hanya bukan di sumber ini: tunjuk
                    # kurikulum yang memuatnya supaya jalan keluarnya jelas.
                    empty_hint=(f'Angkatan {cohort.entry_year} tidak ada pada sumber data '
                        f'yang dipilih; angkatan ini terdaftar di kurikulum '
                        +', '.join(lain)+'. Ganti sumber data di filter paling atas.')
                elif cohort:
                    empty_hint=f'Angkatan {cohort.entry_year} belum punya kelas sama sekali.'
        else:
            empty_reason='no_run'
            codes=list(Period.objects
                .filter(id__in=filtered_classes.values('period_id'))
                .order_by('starts_on').values_list('code',flat=True))
            empty_hint=(f'{class_count} kelas cocok dengan filter ini, tetapi belum ada '
                f'kalkulasi berstatus Completed pada {", ".join(codes) or "periode terpilih"}.')

    radar_average=round(sum(p['value'] for p in radar_points)/len(radar_points),2) if radar_points else 0
    radar_max=max((p['max_bobot'] for p in radar_points),default=100) or 100
    radar_average_coverage=round(
        sum(p['max_bobot'] for p in radar_points)/len(radar_points),2
    ) if radar_points else 0
    filtered_period_count=filtered_classes.values('period_id').distinct().count()
    context={
        'rows':rows,
        'page':page,
        'breakdown':breakdown,
        'class_count':class_count,
        'empty_reason':empty_reason,
        'empty_hint':empty_hint,
        'period_count':filtered_period_count,
        'is_cross_period':filtered_period_count>1,
        'count':page.paginator.count,
        'gaps':rows_qs.filter(status='Not Achieved').count(),
        'radar_points':radar_points,
        'radar_gaps':sum(not point['achieved'] for point in radar_points),
        'radar_average':radar_average,
        'radar_observations':sum(point['sample_count'] for point in radar_points),
        # Radar memakai satuan yang sama dengan pecahan di panel kanan:
        # NilaiBobot pada penggaris MaxBobot, bukan skala 0..100.
        'radar_data':{
            'labels':[p['code'] for p in radar_points],
            # Nilai yang dicapai, pada penggaris penuh 0..100.
            'values':[p['nilai_bobot'] for p in radar_points],
            # Garis biru: bobot CPL yang sudah terukur pada filter ini.
            'ceiling':[p['max_bobot'] for p in radar_points],
            # Garis oranye memakai threshold CPL resmi milik snapshot. Contoh:
            # threshold 70 pada coverage 50 menghasilkan batas 35, bukan 30.
            'minimum':[round(p['max_bobot']*p['target']/100,2) for p in radar_points],
            'normalized':[p['value'] for p in radar_points],
            'thresholds':[p['target'] for p in radar_points],
            'attainment':[p['attainment_percent'] for p in radar_points],
            'cohortTargets':[p['cohort_target'] for p in radar_points],
            'isImported':False,
            'max':100,
        },
        'radar_max':radar_max,
        'radar_average_coverage':radar_average_coverage,
        'radar_average_bobot':round(
            sum(p['nilai_bobot'] for p in radar_points)/len(radar_points),2
        ) if radar_points else 0,
        'achievement_qs':qs,'course_factor':course_factor,
        'selected':selected,
        'curriculums':curriculum_options,
        'periods':period_options,
        'cohorts':cohort_options,
        'courses':course_options,
        'semester_options':sorted({
            n for n in source_classes.filter(
                **({'curriculum_course__curriculum_id':selected['curriculum']}
                   if selected['curriculum'] else {}),
                **({'cohort_id':selected['cohort']}
                   if selected['cohort'] else {}),
                **({'curriculum_course__course_id':selected['course']}
                   if selected['course'] else {}),
            ).values_list('curriculum_course__semester',flat=True) if n
        }),
        'data_sources':data_sources,
        'active_dataset':None,
        'cumulative_from':cumulative_from,
        'cumulative_to':cumulative_to,
        'selected_course':Course.objects.filter(pk=selected['course']).first(),
        'selected_cohort':cohort_obj,
        'is_privileged_dashboard':is_privileged,
        'data_mode':'SUM kontribusi nilai MK pada CPL; dinormalisasi terhadap bobot yang sudah terukur',
    }
    return context


@login_required
def dashboard(request):
    # Kaprodi: beranda hanya berisi tombol fitur. Aktor lain langsung melihat Radar CPL.
    if not request.user.is_superuser and 'KAPRODI' in role_codes(request.user):
        return render(request,'obe/home_kaprodi.html')
    return render(request,'obe/dashboard.html',_cpl_context(request))

@login_required
def radar(request):
    return render(request,'obe/dashboard.html',_cpl_context(request))


@login_required
def matrix(request):
    """Tabel gaya spreadsheet: baris mahasiswa, kolom CPL > MK.

    PAKET = bobot maksimal MK pada CPL itu, MINIMAL = 60% dari paket, dan POIN
    = jumlah kontribusi mahasiswa pada seluruh kolom yang tampil.
    """
    context=_cpl_context(request)
    kolom=[mk for p in context['radar_points'] for mk in p['courses']]
    siswa={}
    if context.get('active_dataset'):
        urut={(mk['cpl_id'],mk['code']):i for i,mk in enumerate(kolom)}
        for source in context['imported_snapshot']['source_rows']:
            result=source.course_result
            course=result.class_ref.curriculum_course.course
            key=(source.measurement.cpl_id,course.code)
            i=urut.get(key)
            if i is None:continue
            student=source.measurement.student
            data=siswa.setdefault(student.id,{
                'nim':student.nim,'nama':student.user.name,
                'smt':result.class_ref.curriculum_course.semester,
                'sel':[None]*len(kolom),'poin':0.0,'package':0.0,
            })
            # Poin MK = nilai akhir (0..100) dibagi 100, dikali bobot mentah MK.
            # Bukan dibagi total bobot CPL: penyebut itu hanya untuk nilai CPL,
            # sedangkan kolom ini berskala PAKET (bobot mentah) seperti workbook.
            nilai=round(float(result.final_score/Decimal('100')*source.course_map.raw_weight),2)
            data['sel'][i]=nilai
            data['poin']+=nilai
            data['package']+=float(source.course_map.raw_weight)
    else:
        urut={(mk['cpl_id'],mk['cc_id']):i for i,mk in enumerate(kolom)}
        factor=context['course_factor']
        for row in (context['achievement_qs']
            .filter(scope='Student',target_ref__cpl__isnull=False)
            .values('student_id','student__nim','student__user__name',
                    'target_ref__cpl_id','run__class_ref__curriculum_course_id',
                    'run__class_ref__curriculum_course__semester','value')):
            key=(row['target_ref__cpl_id'],row['run__class_ref__curriculum_course_id'])
            i=urut.get(key)
            if i is None:continue
            f=factor.get(key)
            if f is None:continue
            data=siswa.setdefault(row['student_id'],{
                'nim':row['student__nim'],'nama':row['student__user__name'],
                'smt':row['run__class_ref__curriculum_course__semester'],
                'sel':[None]*len(kolom),'poin':0.0,
            })
            nilai=round(float(row['value'])*float(f),2)
            data['sel'][i]=nilai
            data['poin']+=nilai
    baris=[]
    if context.get('active_dataset'):
        cell_minimals=[
            float(mk['raw_weight'])*float(context['active_dataset'].threshold)/100
            for mk in kolom
        ]
    else:
        cell_minimals=[float(mk['minimal']) for mk in kolom]
    for data in sorted(siswa.values(),key=lambda d:d['nim']):
        data['poin']=round(data['poin'],2)
        if context.get('active_dataset'):
            data['package']=round(data['package'],2)
            data['minimal']=round(
                data['package']*float(context['active_dataset'].threshold)/100,2,
            )
            data['normalized']=round(
                data['poin']/data['package']*100,2,
            ) if data['package'] else None
            data['gap']=data['poin']<data['minimal']
        data['sel']=[
            {'v':v,'gap':v is not None and v<cell_minimals[i]}
            for i,v in enumerate(data['sel'])
        ]
        # PAKET/MINIMAL dibandingkan hanya pada MK yang benar-benar diambil.
        # MK yang belum diambil tidak boleh menaikkan batas lulus.
        diambil=[i for i,c in enumerate(data['sel']) if c['v'] is not None]
        data['mk_diambil']=len(diambil)
        if context.get('active_dataset'):
            data['paket']=data['package']
        else:
            data['paket']=round(sum(float(kolom[i]['max_bobot']) for i in diambil),2)
            data['minimal']=round(sum(float(kolom[i]['minimal']) for i in diambil),2)
            data['gap']=data['poin']<data['minimal']
        baris.append(data)

    # Pencarian dan saringan status bekerja pada baris yang SUDAH dihitung,
    # bukan pada query: POIN, MINIMAL, dan status lulus baru ada setelah
    # agregasi per mahasiswa selesai.
    cari=request.GET.get('q','').strip()
    status=request.GET.get('status','').strip()
    if status not in ('lulus','tidak'):status=''
    jumlah_semua=len(baris)
    if cari:
        kunci=cari.casefold()
        baris=[row for row in baris
            if kunci in row['nim'].casefold() or kunci in (row['nama'] or '').casefold()]
    # Hitungan lulus/tidak mengikuti hasil pencarian, supaya angka pada tombol
    # menggambarkan apa yang sedang dilihat.
    jumlah_tidak=sum(1 for row in baris if row['gap'])
    jumlah_lulus=len(baris)-jumlah_tidak
    if status:
        baris=[row for row in baris if row['gap']==(status=='tidak')]

    # Pengurutan. Kolom MK memakai kunci 'mk:<indeks>' karena namanya tidak
    # unik: satu kode MK bisa muncul pada beberapa CPL.
    kolom_urut={
        'nim':lambda row:row['nim'],
        'nama':lambda row:(row['nama'] or '').casefold(),
        'poin':lambda row:row['poin'],
        'paket':lambda row:row['paket'],
        'minimal':lambda row:row['minimal'],
        'nilai':lambda row:row.get('normalized'),
        'status':lambda row:row['gap'],
    }
    urut=request.GET.get('sort','nim').strip()
    arah=request.GET.get('dir','asc').strip()
    if arah not in ('asc','desc'):arah='asc'
    ambil=kolom_urut.get(urut)
    if ambil is None and urut.startswith('mk:'):
        nomor=urut[3:]
        if nomor.isdigit() and int(nomor)<len(kolom):
            ambil=lambda row,i=int(nomor):row['sel'][i]['v']
    if ambil is None:
        urut='nim';ambil=kolom_urut['nim']
    # MK yang tidak diambil bernilai None. Baris itu selalu ditaruh di bawah,
    # baik menaik maupun menurun: 'belum ada nilai' bukan nilai terkecil.
    terisi=[row for row in baris if ambil(row) is not None]
    tanpa_nilai=[row for row in baris if ambil(row) is None]
    terisi.sort(key=lambda row:(ambil(row),row['nim']),reverse=(arah=='desc'))
    baris=terisi+tanpa_nilai

    context.update({
        'matrix_sort':urut,
        'matrix_dir':arah,
        'matrix_dir_next':'desc' if arah=='asc' else 'asc',
        'matrix_columns':kolom,
        'matrix_rows':baris,
        'matrix_query':cari,
        'matrix_status':status,
        'matrix_total':jumlah_semua,
        'matrix_pass_count':jumlah_lulus,
        'matrix_fail_count':jumlah_tidak,
        'matrix_filtered':bool(cari or status),
        'paket_total':round(sum(
            (mk.get('raw_weight',mk['max_bobot']) if context.get('active_dataset') else mk['max_bobot'])
            for mk in kolom
        ),2),
        'minimal_total':round(sum(cell_minimals),2),
        'individual_package':bool(context.get('active_dataset')),
        'pass_threshold':(
            context['active_dataset'].threshold
            if context.get('active_dataset') else MK_PASS_THRESHOLD
        ),
    })
    return render(request,'obe/matrix.html',context)

@login_required
def classes(request):
    """Perkuliahan: kelas per mata kuliah, disaring tahun ajaran dan semester.
    Pilihan awal adalah periode yang sedang berjalan (atau periode terbaru milik pengguna)."""
    rows=list(class_pages_for(request.user).select_related('period','curriculum_course__course')
        .order_by('curriculum_course__course__code','code'))
    def split(period):
        parts=period.code.rsplit(' ',1)
        return (parts[0],parts[1].upper()) if len(parts)==2 else (period.code,'')
    periods=sorted({r.period for r in rows},key=lambda p:p.starts_on,reverse=True)
    years=sorted({split(p)[0] for p in periods},reverse=True)
    if 'tahun' in request.GET or 'semester' in request.GET:
        year=request.GET.get('tahun','');semester=request.GET.get('semester','').upper()
    else:
        today=date.today()
        current=next((p for p in periods if p.starts_on<=today<=p.ends_on),periods[0] if periods else None)
        year,semester=split(current) if current else ('','')
    groups={}
    for r in rows:
        y,sm=split(r.period)
        if (year and y!=year) or (semester and sm!=semester):continue
        groups.setdefault(r.curriculum_course.course,[]).append(r)
    return render(request,'obe/classes.html',{'groups':list(groups.items()),'years':years,
        'year':year,'semester':semester,'total':sum(len(v) for v in groups.values())})

@login_required
def students(request):
    query=request.GET.get('q','').strip()
    attention_only=request.GET.get('perhatian')=='1'
    rows=students_for(request.user).select_related('user','cohort__program','cohort__curriculum').order_by('nim')
    if query:rows=rows.filter(Q(nim__icontains=query)|Q(user__name__icontains=query))
    if attention_only:
        # Status dihitung dari profil yang sama dengan halaman detail, jadi daftar
        # dan detail tidak pernah berbeda pendapat tentang CPL di bawah ambang.
        flagged=[]
        for student in rows:
            student.attention=student_attention(student)
            if student.attention['below']:flagged.append(student)
        rows=flagged
    page=Paginator(rows,20).get_page(request.GET.get('page'))
    for student in page:
        if not hasattr(student,'attention'):student.attention=student_attention(student)
    return render(request,'obe/students.html',{
        'page':page,'query':query,'attention_only':attention_only,
    })

@login_required
def student_cpl_detail(request,nim):
    student=get_object_or_404(
        students_for(request.user).select_related('user','cohort__program','cohort__curriculum'),
        nim=nim,
    )
    # Filter semester kumulatif (AR-52/AR-55): capaian dari semester 1 sampai semester ke-N.
    semesters=student_semesters(student)
    try:selected=int(request.GET.get('semester') or 0)
    except ValueError:selected=0
    if selected not in semesters:selected=0
    until=selected or None
    profile=annotate_cpl_thresholds(build_imported_student_profile(student,until) or build_student_cpl_profile(student,until))
    return render(request,'obe/student_cpl_detail.html',{
        'student':student,
        'profile':profile,
        'semesters':semesters,'selected_semester':selected,
        'radar_data':{
            'labels':[group['code'] for group in profile['groups']],
            'values':[float(group['value']) for group in profile['groups']],
        },
    })

def _class_roles(user, cl):
    """Peran pengguna terhadap satu kelas: dosen (ditugaskan), gpm, kaprodi."""
    if user.is_superuser:return {'dosen','gpm','kaprodi'}
    du=domain_user(user)
    codes=set(UserRole.objects.filter(user=du,program_id=cl.curriculum_course.curriculum.program_id).values_list('role__code',flat=True))
    roles=set()
    if 'DOSEN_PENGAMPU' in codes and TeachingAssignment.objects.filter(user=du,class_ref=cl).exists():roles.add('dosen')
    if 'GPM' in codes:roles.add('gpm')
    if 'KAPRODI' in codes:roles.add('kaprodi')
    return roles

@login_required
def class_detail(request,pk):
    cl=get_object_or_404(class_pages_for(request.user).select_related('period','curriculum_course__course','curriculum_course__curriculum'),pk=pk)
    rps=latest_rps(pk)
    roles=_class_roles(request.user,cl)
    assessments=list(Assessment.objects.filter(rps=rps).order_by('code'))
    parts={}
    for p in AssessmentCpmkMap.objects.filter(assessment__in=assessments).select_related('rps_cpmk__cpmk').order_by('rps_cpmk__cpmk__code'):
        parts.setdefault(p.assessment_id,[]).append(p)
    for a in assessments:a.parts=parts.get(a.id,[])
    ctx={'cl':cl,'rps':rps,'roles':roles,'assessments':assessments,
        'reviews':Approval.objects.filter(rps__class_ref=cl).select_related('rps','reviewer').order_by('-decided_at') if roles else [],
        'meetings':RpsMeeting.objects.filter(rps=rps).order_by('week'),
        'outcomes':RpsCpmk.objects.filter(rps=rps).select_related('cpmk').order_by('cpmk__code'),
        'links':CpmkCplMap.objects.filter(rps_cpmk__rps=rps).select_related('rps_cpmk__cpmk','course_cpl_map__cpl')
            .order_by('rps_cpmk__cpmk__code','course_cpl_map__cpl__code')}
    # Nilai dan hasil hanya untuk dosen kelas, GPM, dan Kaprodi; mahasiswa tidak melihat nilai teman.
    official=verified_rps(pk) if roles else None
    draft_count=released_count=0;last_release=None
    if official:
        graded=list(Assessment.objects.filter(rps=official,status='Published').order_by('code'))
        latest={}
        for s in Score.objects.filter(enrollment__class_ref=cl,assessment__in=graded).order_by('attempt'):
            latest[(s.enrollment_id,s.assessment_id)]=s
        ctx['graded']=graded
        ctx['score_rows']=[{'nim':e.student.nim,'name':e.student.user.name,'cells':[latest.get((e.id,a.id)) for a in graded]}
            for e in Enrollment.objects.filter(class_ref=cl).select_related('student__user').order_by('student__nim')]
        draft_count=sum(s.status=='Draft' for s in latest.values())
        released_count=sum(s.status=='Released' for s in latest.values())
        last_release=max((s.released_at for s in latest.values() if s.released_at),default=None)
    # Mahasiswa peserta kelas hanya melihat nilai miliknya sendiri dan hanya yang
    # sudah Released (SRS 3.1: mahasiswa hanya melihat data dirinya sendiri).
    if not roles and not request.user.is_superuser:
        mine=Enrollment.objects.filter(class_ref=cl,student__user=domain_user(request.user)).first()
        own_rps=verified_rps(pk) if mine else None
        if own_rps:
            released={}
            for s in (Score.objects.filter(enrollment=mine,assessment__rps=own_rps,status='Released')
                    .select_related('assessment').order_by('attempt')):
                released[s.assessment_id]=s
            ctx['my_rps']=own_rps
            ctx['my_scores']=[{'assessment':a,'score':released.get(a.id)}
                for a in Assessment.objects.filter(rps=own_rps,status='Published').order_by('code')]
    run=CalculationRun.objects.filter(class_ref=cl,status='Completed').order_by('-completed_at').first() if roles else None
    if run:
        ctx['run']=run
        ctx['results']=(Achievement.objects.filter(run=run,scope='Class')
            .select_related('target_ref__cpl','target_ref__cpmk').order_by('target_ref__cpl__code','target_ref__cpmk__code'))
    ctx.update(official=official,draft_count=draft_count,released_count=released_count,
        steps=[('RPS disiapkan',bool(rps)),
               ('RPS diajukan',bool(rps and rps.status in ('Submitted','Verified'))),
               ('RPS diverifikasi',bool(rps and rps.status=='Verified')),
               ('Nilai diunggah',draft_count+released_count>0),
               ('Nilai dirilis',released_count>0 and draft_count==0),
               ('Capaian dihitung',bool(run) and released_count>0 and (last_release is None or run.completed_at>=last_release))])
    return render(request,'obe/class_detail.html',ctx)

def _upload(request):
    f=request.FILES.get('berkas')
    if not f:raise ValidationError('Pilih berkas Excel lebih dulu.')
    if not f.name.lower().endswith('.xlsx'):raise ValidationError('Berkas harus berformat .xlsx.')
    return f

@login_required
@require_POST
def class_action(request,pk):
    """Satu pintu untuk tombol di halaman kelas; aturan tetap dijaga di layanan."""
    cl=get_object_or_404(class_pages_for(request.user),pk=pk)
    action=request.POST.get('aksi','')
    try:
        if action in ('ajukan_rps','verifikasi_rps','kembalikan_rps') and request.POST.get('rps_id'):
            current=latest_rps(cl.id)
            if not current or str(current.pk)!=request.POST['rps_id']:
                raise ValidationError('Versi RPS berubah. Muat ulang halaman dan periksa versi terbaru sebelum mengambil keputusan.')
        if action=='impor_rps':
            f=_upload(request)
            rps,n=import_rps_workbook(request.user,cl.id,f.read(),f.name)
            messages.success(request,f'RPS versi {rps.version} tersimpan sebagai Draft: {n["cpmk"]} CPMK, {n["cpmk_cpl"]} pemetaan CPMK–CPL, {n["asesmen"]} asesmen, {n["pertemuan"]} pertemuan. Periksa isinya, lalu tekan Ajukan RPS.')
        elif action=='ajukan_rps':
            rps=latest_rps(cl.id)
            if not rps:raise ValidationError('Belum ada RPS untuk diajukan.')
            if settings.OBE_AUTO_VERIFY_RPS:
                submit_and_verify_rps(request.user,rps.pk)
                messages.success(request,f'RPS versi {rps.version} diajukan dan langsung terverifikasi (asumsi: verifikasi oleh aplikasi verifikator). Dosen sekarang dapat mengunggah nilai.')
            else:
                submit_rps(request.user,rps.pk)
                messages.success(request,f'RPS versi {rps.version} diajukan dan menunggu verifikasi GPM.')
        elif action=='verifikasi_rps':
            rps=latest_rps(cl.id)
            if not rps:raise ValidationError('Belum ada RPS untuk diverifikasi.')
            verify_rps(request.user,rps.pk)
            messages.success(request,f'RPS versi {rps.version} diverifikasi. Dosen sekarang dapat mengunggah nilai.')
        elif action=='kembalikan_rps':
            rps=latest_rps(cl.id)
            if not rps:raise ValidationError('Belum ada RPS untuk dikembalikan.')
            return_rps(request.user,rps.pk,request.POST.get('catatan',''))
            messages.success(request,f'RPS versi {rps.version} dikembalikan kepada dosen untuk diperbaiki. Catatan tersimpan dalam riwayat review.')
        elif action=='impor_nilai':
            f=_upload(request)
            n=import_score_workbook(request.user,cl.id,f.read(),f.name)
            extra=f', {n["sudah_released"]} sudah Released dan tidak diubah' if n['sudah_released'] else ''
            if n['baru']+n['diperbarui']==0:
                messages.success(request,f'Tidak ada nilai yang berubah: {n["sudah_released"]} nilai sudah Released dan terkunci.')
            else:
                messages.success(request,f'Nilai tersimpan sebagai Draft: {n["baru"]} baru, {n["diperbarui"]} diperbarui{extra}. Periksa, lalu tekan Rilis semua nilai.')
            if n.get('kolom'):
                # Berkas luar (SIAP / sheet MK): tampilkan pemetaan agar dosen dapat memeriksanya.
                pairs=', '.join(f'"{h}" → {code}' for h,code in n['kolom'])
                note=f'Format dikenali: {n["format"]} (sheet {n["sheet"]}). Kolom dipakai: {pairs}.'
                if n['dilewati']:note+=f' {n["dilewati"]} NIM bukan peserta kelas ini dilewati.'
                if n.get('tanpa_kolom'):note+=f' Asesmen tanpa kolom di berkas: {", ".join(n["tanpa_kolom"])}.'
                messages.info(request,note)
        elif action=='rilis_nilai':
            count=release_class_scores(request.user,cl.id)
            messages.success(request,f'{count} nilai dirilis dan sekarang terkunci.')
        elif action=='hitung':
            # Hitung capaian milik dosen pengampu kelas; Kaprodi hanya melihat hasil.
            if 'dosen' not in _class_roles(request.user,cl):raise PermissionDenied
            calculate_class(request.user,cl.id)
            messages.success(request,'Capaian kelas dihitung. Hasilnya ada di bagian Hasil perhitungan.')
        else:
            raise Http404
    except PermissionDenied:
        messages.error(request,'Anda tidak berwenang melakukan aksi ini pada kelas ini.')
    except ValidationError as exc:
        if action in ('impor_rps','impor_nilai'):
            messages.error(request,'Impor ditolak. Tidak ada data yang disimpan. Perbaiki hal berikut:')
            for text in exc.messages:messages.error(request,text)
        else:
            messages.error(request,' '.join(exc.messages))
    return redirect('class_detail',pk=cl.pk)

@login_required
def class_template(request,pk,kind):
    cl=get_object_or_404(class_pages_for(request.user).select_related('period','curriculum_course__course'),pk=pk)
    require_role(request.user,['DOSEN_PENGAMPU'],cl.id)
    safe=''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in cl.code)
    try:
        if kind=='rps':data,name=build_rps_template(cl),f'template-rps-{safe}.xlsx'
        elif kind=='nilai':data,name=build_score_template(cl),f'template-nilai-{safe}.xlsx'
        else:raise Http404
    except ValidationError as exc:
        messages.error(request,' '.join(exc.messages))
        return redirect('class_detail',pk=cl.pk)
    response=HttpResponse(data,content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition']=f'attachment; filename="{name}"'
    return response

@login_required
def trace(request,pk):
    ach=get_object_or_404(achievements_for(request.user),pk=pk)
    ids=[ach.id] if ach.scope=='Student' else AchievementMember.objects.filter(achievement=ach).values_list('member_id',flat=True)
    src=AchievementSource.objects.filter(achievement_id__in=ids).select_related('score__assessment','achievement__student','assessment_map__rps_cpmk__cpmk').order_by('achievement__student_id','score_id')
    page=Paginator(src,50).get_page(request.GET.get('page'))
    # Penanda warna: skor asesmen (persen dari skor maksimum) atau hasil individu di bawah ambang.
    threshold=ach.target_ref.threshold if ach.target_ref_id else Decimal(MK_PASS_THRESHOLD)
    for s in page:
        max_score=s.score.assessment.max_score or 0
        s.score_below=bool(max_score) and s.score.raw_score*100/max_score<threshold
        s.result_below=s.achievement.value<threshold
    return render(request,'obe/trace.html',{'ach':ach,'page':page,'threshold':threshold,
        'ach_below':ach.value<threshold})

@login_required
def cqi_list(request):
    # Student and advisor do not receive internal CQI findings or evidence.
    if not privileged(request.user):raise PermissionDenied
    # CQI disembunyikan sementara; superuser tetap bisa memeriksa.
    if not settings.OBE_SHOW_CQI and not request.user.is_superuser:raise Http404
    qs=Cqi.objects.filter(achievement_id__in=achievements_for(request.user).values('id')).select_related('achievement','owner')
    records=[{'cqi':q,'actions':CqiAction.objects.filter(cqi=q),'verifications':CqiVerification.objects.filter(cqi=q).select_related('evidence','followup_achievement')} for q in qs]
    return render(request,'obe/cqi.html',{'records':records})

@login_required
def ai_list(request):
    if not request.user.is_superuser:raise PermissionDenied
    return render(request,'obe/ai.html',{'rows':AiSuggestion.objects.select_related('prompt','output','decided_by')})

@login_required
def table_list(request):
    if not request.user.is_superuser:raise PermissionDenied
    rows=[{'name':m._meta.verbose_name,'count':m.objects.count(),'model':m._meta.model_name} for m in apps.get_app_config('obe').get_models() if m is not LoginProfile]
    return render(request,'obe/tables.html',{'rows':rows})

@login_required
def export_csv(request,table):
    if not request.user.is_superuser:raise PermissionDenied
    try:model=apps.get_model('obe',table)
    except LookupError:raise Http404
    if model is LoginProfile:raise Http404
    response=HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition']=f'attachment; filename="{model._meta.model_name}.csv"'
    writer=csv.writer(response);fields=[f for f in model._meta.fields if f.name!='body'];writer.writerow([f.column for f in fields])
    for obj in model.objects.iterator():
        values=[]
        for f in fields:
            value=getattr(obj,f.attname)
            if isinstance(value,str) and value.startswith(('=','+','-','@','\t','\r')):value="'"+value
            values.append(value)
        writer.writerow(values)
    return response

@login_required
def evidence_download(request,pk):
    e=get_object_or_404(Evidence,pk=pk)
    if e.cqi_action_id:
        if not privileged(request.user):raise PermissionDenied
        if not settings.OBE_SHOW_CQI and not request.user.is_superuser:raise Http404
        get_object_or_404(achievements_for(request.user),pk=e.cqi_action.cqi.achievement_id)
    else:
        cl=e.rps.class_ref_id if e.rps_id else e.assessment.rps.class_ref_id
        get_object_or_404(class_pages_for(request.user),pk=cl)
        if e.visibility=='InternalQA' and not privileged(request.user):raise PermissionDenied
    root=settings.DATA_DIR.resolve();path=(root/e.storage_key).resolve()
    if root not in path.parents or not path.is_file():raise Http404
    import hashlib
    if hashlib.sha256(path.read_bytes()).hexdigest()!=e.sha256:raise Http404('Checksum mismatch')
    return FileResponse(path.open('rb'),as_attachment=True,filename=e.filename,content_type=e.mime_type)
