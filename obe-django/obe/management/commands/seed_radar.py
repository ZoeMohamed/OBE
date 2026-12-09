"""Dataset 10 MK yang terisolasi, khusus untuk menguji radar CPL/MK/RC.

Seeder ini memakai program, kurikulum, angkatan, dan periode ber-prefix R26-
agar tidak berbenturan dengan dataset demo utama yang sekarang juga sudah
multi-MK. Mesin perhitungan resmi tetap dipanggil supaya hasil berasal dari
CalculationRun dan mempunyai provenance.

Tiga aturan bobot dipenuhi agar aritmetikanya lengkap:
  1. faktor MK selalu dinormalisasi terhadap total bobot mentah MK yang masuk.
     CPL-01 sengaja memakai 0.7 + 0.7 = 1.4 (140%), sehingga kedua faktor MK
     menjadi 0.7 / 1.4 = 0.5 (50%).
  2. per pasangan (MK, CPL), jumlah bobot RC->CPL = 1.0  -> nilai CPL dari MK
     berskala 0-100, bukan pecahan dari skala itu
  3. per assessment, jumlah bobot RC = 1.0 dan jumlah course_weight = 1.0

Semua baris memakai prefix id "R26-" sehingga --reset menghapus persis dataset
ini dan tidak menyentuh demo asli.
"""
import random
from datetime import datetime, timezone as dt_timezone
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from obe.models import *
from obe.services import calculate_class

P = 'R26-'
D = Decimal
CENT = D('.01')


def ts(text):
    return datetime.fromisoformat(text).replace(tzinfo=dt_timezone.utc)


CPLS = [
    ('CPL-01', 'Menerapkan konsep matematis, logika, dan dasar komputasi untuk memodelkan persoalan.'),
    ('CPL-02', 'Merancang, menganalisis, dan mengimplementasikan algoritma serta struktur data yang efisien.'),
    ('CPL-03', 'Membangun perangkat lunak mulai dari analisis kebutuhan sampai pengujian.'),
    ('CPL-04', 'Mengelola, memodelkan, dan mengolah data serta informasi organisasi.'),
    ('CPL-05', 'Merancang dan mengelola infrastruktur jaringan dan sistem komputer.'),
    ('CPL-06', 'Menerapkan metode sains data dan kecerdasan buatan untuk menghasilkan keputusan berbasis bukti.'),
    ('CPL-07', 'Bekerja dalam tim lintas peran dan mengomunikasikan hasil kerja secara profesional.'),
    ('CPL-08', 'Menjunjung etika profesi dan melakukan pembelajaran sepanjang hayat.'),
]

# key, kode, nama, sks, semester, periode, bobot mentah MK->CPL, offset kesulitan,
# dosen pengampu, prasyarat
COURSES = [
    ('MK01', 'IF211', 'Logika dan Matematika Diskret', 3, 1, 'P1',
     {'CPL-01': '0.7'}, 2, 'U02', None),
    ('MK02', 'IF212', 'Dasar-dasar Pemrograman', 4, 1, 'P1',
     {'CPL-02': '0.4'}, 3, P + 'U01', None),
    ('MK03', 'IF213', 'Pengantar Sistem dan Organisasi Komputer', 3, 1, 'P1',
     {'CPL-01': '0.7', 'CPL-05': '0.3'}, -1, P + 'U02', None),
    ('MK04', 'IF214', 'Literasi dan Pengolahan Data', 3, 1, 'P1',
     {'CPL-04': '0.3', 'CPL-06': '0.6'}, 1, P + 'U03', None),
    ('MK05', 'IF215', 'Komunikasi Ilmiah dan Etika Profesi', 2, 1, 'P1',
     {'CPL-07': '0.4', 'CPL-08': '0.6'}, 5, P + 'U04', None),
    ('MK06', 'IF221', 'Algoritma dan Struktur Data', 4, 2, 'P2',
     {'CPL-02': '0.4', 'CPL-03': '0.1'}, -8, 'U02', 'MK02'),
    ('MK07', 'IF222', 'Sistem Basis Data', 3, 2, 'P2',
     {'CPL-03': '0.15', 'CPL-04': '0.7', 'CPL-06': '0.4'}, 0, P + 'U03', 'MK04'),
    ('MK08', 'IF223', 'Pemrograman Berorientasi Objek', 3, 2, 'P2',
     {'CPL-02': '0.2', 'CPL-03': '0.4'}, -2, P + 'U01', 'MK02'),
    ('MK09', 'IF224', 'Jaringan Komputer', 3, 2, 'P2',
     {'CPL-05': '0.7'}, -6, P + 'U02', 'MK03'),
    ('MK10', 'IF225', 'Proyek Perangkat Lunak Dasar', 3, 2, 'P2',
     {'CPL-03': '0.35', 'CPL-07': '0.6', 'CPL-08': '0.4'}, 3, P + 'U05', 'MK05'),
]

# tiga RC (CPMK) per MK: pernyataan, ranah bloom, level bloom
RCS = {
    'MK01': [('Menjelaskan proposisi dan penalaran logis', 'C', 2),
             ('Menerapkan himpunan, relasi, dan fungsi pada persoalan komputasi', 'C', 3),
             ('Menganalisis struktur graf dan rekursi sederhana', 'C', 4)],
    'MK02': [('Menjelaskan tipe data, ekspresi, dan alur kendali', 'C', 2),
             ('Menerapkan fungsi dan modularisasi program', 'C', 3),
             ('Menyusun program terstruktur untuk persoalan sederhana', 'C', 3)],
    'MK03': [('Menjelaskan representasi data dan aritmetika komputer', 'C', 2),
             ('Menganalisis organisasi prosesor dan hierarki memori', 'C', 4),
             ('Menjelaskan peran sistem operasi dan antarmuka perangkat keras', 'C', 2)],
    'MK04': [('Menjelaskan siklus hidup data dan kualitas data', 'C', 2),
             ('Menerapkan pembersihan dan transformasi data', 'C', 3),
             ('Menyajikan ringkasan statistik dan visualisasi yang tepat', 'C', 4)],
    'MK05': [('Menyusun tulisan ilmiah dengan sitasi yang benar', 'C', 3),
             ('Mempresentasikan gagasan teknis secara runtut', 'A', 3),
             ('Menganalisis dilema etika profesi bidang informatika', 'C', 4)],
    'MK06': [('Menganalisis kompleksitas waktu dan ruang', 'C', 4),
             ('Menerapkan struktur data linier dan non-linier', 'C', 3),
             ('Merancang algoritma untuk persoalan pencarian dan pengurutan', 'C', 6)],
    'MK07': [('Memodelkan data dengan ER dan normalisasi', 'C', 4),
             ('Menerapkan SQL untuk manipulasi dan kueri data', 'C', 3),
             ('Merancang skema basis data untuk kebutuhan organisasi', 'C', 6)],
    'MK08': [('Menjelaskan enkapsulasi, pewarisan, dan polimorfisme', 'C', 2),
             ('Menerapkan perancangan kelas dan antarmuka', 'C', 3),
             ('Membangun aplikasi berorientasi objek yang teruji', 'C', 6)],
    'MK09': [('Menjelaskan model lapisan dan protokol jaringan', 'C', 2),
             ('Menerapkan pengalamatan IP dan perutean dasar', 'C', 3),
             ('Menganalisis unjuk kerja dan keamanan jaringan', 'C', 4)],
    'MK10': [('Menyusun dokumen kebutuhan dan rencana proyek', 'C', 3),
             ('Menerapkan kerja tim dan kendali versi', 'A', 3),
             ('Membangun dan mendemonstrasikan produk perangkat lunak', 'C', 6)],
}

# pola bobot RC->CPL menurut jumlah CPL yang dipetakan MK; tiap pola berjumlah 1.0
RC_PATTERN = {
    1: [[(0, '0.40'), (1, '0.35'), (2, '0.25')]],
    2: [[(0, '0.60'), (1, '0.40')], [(1, '0.35'), (2, '0.65')]],
    3: [[(0, '0.70'), (1, '0.30')], [(1, '0.50'), (2, '0.50')], [(0, '0.30'), (2, '0.70')]],
}

ASSESSMENTS = [
    ('A-01', 'Tugas Individu', 'Assignment', '0.20', {0: '1'}),
    ('A-02', 'Kuis Tengah Semester', 'Quiz', '0.15', {0: '0.5', 1: '0.5'}),
    ('A-03', 'Proyek Kelompok', 'Project', '0.25', {1: '0.4', 2: '0.6'}),
    ('A-04', 'Ujian Akhir Semester', 'Exam', '0.40', {0: '0.3', 1: '0.3', 2: '0.4'}),
]

RUBRIC_ITEMS = [('Ketepatan konsep dan penalaran', D('40')),
                ('Kualitas analisis atau implementasi', D('35')),
                ('Komunikasi, sistematika, dan bukti kerja', D('25'))]

LEVELS = [(1, 'Belum memenuhi kriteria', D('0'), D('0.599')),
          (2, 'Sebagian memenuhi, perlu revisi', D('0.60'), D('0.749')),
          (3, 'Memenuhi kriteria', D('0.75'), D('0.849')),
          (4, 'Melampaui kriteria', D('0.85'), D('1'))]

PERIODS = {'P1': (ts('2025-08-04T08:00:00'), ts('2026-01-16T10:00:00'), ts('2025-07-20T09:00:00')),
           'P2': (ts('2026-02-09T08:00:00'), ts('2026-07-17T10:00:00'), ts('2026-01-28T09:00:00'))}

TOPICS = ['Kontrak kuliah dan peta capaian', 'Konsep dasar', 'Studi kasus awal', 'Latihan terbimbing',
          'Asesmen formatif 1', 'Pendalaman materi', 'Diskusi kelompok', 'Review tengah semester',
          'Penerapan lanjutan', 'Praktikum mandiri', 'Presentasi kemajuan', 'Integrasi antar topik',
          'Studi kasus industri', 'Asesmen proyek', 'Sintesis dan refleksi', 'Evaluasi akhir']


class Command(BaseCommand):
    help = 'Seed kurikulum 10 MK / 8 CPL / 30 RC yang saling berkaitan untuk menguji radar capaian.'

    def add_arguments(self, parser):
        parser.add_argument('--students', type=int, default=40, help='jumlah mahasiswa angkatan baru (default 40)')
        parser.add_argument('--seed', type=int, default=20260915, help='seed PRNG agar nilai reproducible')
        parser.add_argument('--username', help='login Django yang menjalankan perhitungan (default: superuser pertama)')
        parser.add_argument('--no-calc', action='store_true', help='hanya struktur dan nilai, tanpa menghitung capaian')
        parser.add_argument('--reset', action='store_true', help='hapus dataset R26- lalu seed ulang')

    def handle(self, *args, **opts):
        if not Program.objects.filter(pk='PRG01').exists():
            raise CommandError('Jalankan "manage.py seed_demo" dahulu; seeder ini menumpang program dan kebijakan formula demo.')
        if opts['reset']:
            self.purge()
        if Curriculum.objects.filter(pk=P + 'CUR').exists():
            raise CommandError('Dataset R26- sudah ada. Pakai --reset untuk membangun ulang.')
        with transaction.atomic():
            self.build(opts['students'], random.Random(opts['seed']))
        if opts['no_calc']:
            self.stdout.write(self.style.SUCCESS('Struktur selesai. Jalankan perhitungan dengan: manage.py seed_radar --reset (tanpa --no-calc) atau manage.py calculate_class <class_id> --username <login>.'))
            return
        self.compute(opts.get('username'))

    # ------------------------------------------------------------------ reset
    def purge(self):
        with transaction.atomic():
            runs = CalculationRun.objects.filter(class_ref__id__startswith=P)
            ach = Achievement.objects.filter(run__in=runs)
            CqiVerification.objects.filter(cqi__achievement__in=ach).delete()
            CqiAction.objects.filter(cqi__achievement__in=ach).delete()
            Cqi.objects.filter(achievement__in=ach).delete()
            AchievementSource.objects.filter(achievement__in=ach).delete()
            AchievementMember.objects.filter(achievement__in=ach).delete()
            AchievementMember.objects.filter(member__in=ach).delete()
            ach.delete()
            runs.delete()
            order = [RubricScore, Score, Enrollment, RubricLevel, RubricItem, Rubric, MeetingAssessment,
                     AssessmentCpmkMap, Assessment, LearningMaterial, MeetingSubCpmk, RpsMeeting, SubCpmk,
                     CpmkCplMap, RpsCpmk, Rps, TeachingAssignment, ClassSection, OutcomeTarget, CourseCplMap,
                     CourseKnowledgeMap, CurriculumCourse, Cpmk, Course, StudentAdvisor, Student, UserRole,
                     Cohort, CplProfileMap, Cpl, GraduateProfile, KnowledgeArea, Curriculum, FormulaPolicy,
                     AppUser, Period, Program]
            removed = 0
            for model in order:
                removed += model.objects.filter(pk__startswith=P).delete()[0]
            self.stdout.write(f'reset: {removed} baris R26- dihapus')

    # ------------------------------------------------------------------ build
    def build(self, n_students, rng):
        out = self.stdout.write
        owner = AppUser.objects.get(pk='U01')
        gpm = AppUser.objects.get(pk='U03')
        wali = AppUser.objects.get(pk='U04')
        base_formula = FormulaPolicy.objects.get(pk='F1')
        role_dosen = Role.objects.get(code='DOSEN_PENGAMPU')
        role_mhs = Role.objects.get(code='MAHASISWA')

        program = Program.objects.create(
            id=P + 'PRG', code='R26-DEMO', name='Program Uji Radar R26',
        )
        formula = FormulaPolicy.objects.create(
            id=P + 'F1', program=program, code=base_formula.code,
            version=base_formula.version, threshold=base_formula.threshold,
            target_percent=base_formula.target_percent,
            missing_score_rule=base_formula.missing_score_rule,
            draft_rule=base_formula.draft_rule,
            parameters=base_formula.parameters,
            effective_from=base_formula.effective_from,
        )
        for key,(start,end,closed_at) in PERIODS.items():
            Period.objects.create(
                id=P + key,
                code='R26 2025/2026 ' + ('GANJIL' if key=='P1' else 'GENAP'),
                starts_on=start.date(), ends_on=end.date(), closed_at=closed_at,
            )

        lecturers = [AppUser(id=f'{P}U0{i}', name=f'Dosen Pengampu {i} KUR-2026',
                             email=f'r26.dosen{i}@example.invalid', status='Active') for i in range(1, 6)]
        AppUser.objects.bulk_create(lecturers)
        UserRole.objects.bulk_create([UserRole(id=f'{P}UR-D{i}', user_id=f'{P}U0{i}', role=role_dosen, program=program)
                                      for i in range(1, 6)])

        cur = Curriculum.objects.create(id=P + 'CUR', program=program, code='KUR-2026', version=1,
                                        status='Approved', owner=owner, approved_at=ts('2025-07-01T09:00:00'))
        GraduateProfile.objects.bulk_create([
            GraduateProfile(id=f'{P}PL{i}', curriculum=cur, code=f'PL-0{i}', statement=s)
            for i, s in enumerate(['Pengembang perangkat lunak', 'Pengelola data dan informasi',
                                   'Administrator jaringan dan sistem'], start=1)])
        KnowledgeArea.objects.bulk_create([
            KnowledgeArea(id=f'{P}BK{i}', curriculum=cur, code=c, name=n)
            for i, (c, n) in enumerate([('BK-DASAR', 'Dasar komputasi'), ('BK-RPL', 'Rekayasa perangkat lunak'),
                                        ('BK-DATA', 'Data dan kecerdasan buatan'),
                                        ('BK-SISTEM', 'Sistem dan jaringan')], start=1)])

        cpl = {}
        for i, (code, statement) in enumerate(CPLS, start=1):
            cpl[code] = Cpl.objects.create(id=f'{P}CPL{i:02d}', curriculum=cur, code=code, statement=statement,
                                           version=1, status='Active', owner=owner)
        CplProfileMap.objects.bulk_create([
            CplProfileMap(id=f'{P}CPM{i:02d}', cpl=cpl[code], profile_id=f'{P}PL{(i % 3) + 1}',
                          rationale='Profil lulusan didukung oleh capaian ini')
            for i, (code, _) in enumerate(CPLS, start=1)])

        cohort = Cohort.objects.create(id=P + 'COH', program=program, curriculum=cur, entry_year=2025, status='Active')

        courses, ccs, classes, rpses = {}, {}, {}, {}
        cc_cpl_map, rc_rows, rc_cpl_rows = {}, {}, []
        cpmks, meetings, subcpmks, mats, msc, assessments, acm, rubrics, ritems, rlevels = [], [], [], [], [], [], [], [], [], []
        m_assess, teaching = [], []

        for key, code, name, credits, semester, period, cpl_weights, _off, dosen, prasyarat in COURSES:
            courses[key] = Course.objects.create(id=P + key, program=program, code=code, name=name, credits=credits)
            ccs[key] = CurriculumCourse.objects.create(id=f'{P}CC-{key}', curriculum=cur, course=courses[key], semester=semester)
            CourseKnowledgeMap.objects.create(id=f'{P}CKM-{key}', curriculum_course=ccs[key],
                                              knowledge_area_id=f'{P}BK{(int(key[2:]) % 4) + 1}')
            ordered = sorted(cpl_weights)
            for idx, cpl_code in enumerate(ordered, start=1):
                rationale = f'Bobot MK terhadap {cpl_code} pada KUR-2026'
                if prasyarat:
                    rationale += f'; berlanjut dari {courses[prasyarat].code}'
                cc_cpl_map[(key, cpl_code)] = CourseCplMap.objects.create(
                    id=f'{P}MKCPL-{key}-{idx}', curriculum_course=ccs[key], cpl=cpl[cpl_code],
                    contribution=D(cpl_weights[cpl_code]), version=1, status='Approved', rationale=rationale)

            start, end, _set_at = PERIODS[period]
            classes[key] = ClassSection.objects.create(id=f'{P}K-{key}', curriculum_course=ccs[key], cohort=cohort,
                                                       period_id=P + period, code='A', delivery_type='Regular',
                                                       status='Completed')
            teaching.append(TeachingAssignment(id=f'{P}TA-{key}', class_ref=classes[key], user_id=dosen,
                                               responsibility='Coordinator'))
            rpses[key] = Rps.objects.create(id=f'{P}RPS-{key}', class_ref=classes[key], version=1,
                                            title=f'RPS {name}', status='Verified', author_id=dosen,
                                            submitted_at=start, verified_by=gpm, verified_at=end)

            for n, (statement, domain, level) in enumerate(RCS[key], start=1):
                cpmks.append(Cpmk(id=f'{P}CP-{key}-{n}', course=courses[key], code=f'CPMK-0{n}', statement=statement,
                                  bloom_domain=domain, bloom_level=level, version=1, status='Approved'))
                rc_rows[(key, n - 1)] = RpsCpmk(id=f'{P}RC-{key}-{n}', rps=rpses[key], cpmk_id=f'{P}CP-{key}-{n}')
                subcpmks.append(SubCpmk(id=f'{P}SUB-{key}-{n}', rps_cpmk_id=f'{P}RC-{key}-{n}', code=f'Sub-CPMK-0{n}',
                                        statement=f'Indikator terukur untuk {statement.lower()}',
                                        bloom_domain=domain, bloom_level=max(1, level - 1)))
            for pattern_idx, cpl_code in enumerate(ordered):
                for rc_idx, weight in RC_PATTERN[len(ordered)][pattern_idx]:
                    rc_cpl_rows.append(CpmkCplMap(
                        id=f'{P}CM-{key}-{cpl_code[-2:]}-{rc_idx + 1}', rps_cpmk_id=f'{P}RC-{key}-{rc_idx + 1}',
                        course_cpl_map=cc_cpl_map[(key, cpl_code)], contribution=D(weight),
                        rationale=f'Porsi RC terhadap {cpl_code}; total RC per pasangan MK-CPL = 1', status='Approved'))

            for week in range(1, 17):
                meetings.append(RpsMeeting(id=f'{P}MT-{key}-{week:02d}', rps=rpses[key], week=week,
                                           topic=f'{TOPICS[week - 1]} — {name}', method='Kuliah dan praktik',
                                           minutes=150 if credits >= 3 else 100))
                mats.append(LearningMaterial(id=f'{P}LM-{key}-{week:02d}', meeting_id=f'{P}MT-{key}-{week:02d}',
                                             title=f'Bahan pertemuan {week} {code}',
                                             reference_text=f'Modul {code} bab {week}'))
                rc_no = 1 if week <= 5 else (2 if week <= 11 else 3)
                msc.append(MeetingSubCpmk(id=f'{P}MSC-{key}-{week:02d}', meeting_id=f'{P}MT-{key}-{week:02d}',
                                          sub_cpmk_id=f'{P}SUB-{key}-{rc_no}'))

            for a_idx, (a_code, a_name, a_type, weight, rc_weights) in enumerate(ASSESSMENTS, start=1):
                aid = f'{P}A-{key}-{a_idx}'
                assessments.append(Assessment(id=aid, rps=rpses[key], code=a_code, name=a_name, type=a_type,
                                              course_weight=D(weight), max_score=D('100'), status='Published',
                                              due_at=end))
                for rc_idx, rc_weight in rc_weights.items():
                    acm.append(AssessmentCpmkMap(id=f'{P}AM-{key}-{a_idx}-{rc_idx + 1}', assessment_id=aid,
                                                 rps_cpmk_id=f'{P}RC-{key}-{rc_idx + 1}', weight=D(rc_weight)))
                m_assess.append(MeetingAssessment(id=f'{P}MA-{key}-{a_idx}', meeting_id=f'{P}MT-{key}-{[5, 8, 14, 16][a_idx - 1]:02d}',
                                                  assessment_id=aid))
                rid = f'{P}RUB-{key}-{a_idx}'
                rubrics.append(Rubric(id=rid, assessment_id=aid, version=1, name=f'Rubrik {a_name}', status='Published'))
                for i_idx, (criterion, max_score) in enumerate(RUBRIC_ITEMS, start=1):
                    iid = f'{P}RI-{key}-{a_idx}-{i_idx}'
                    ritems.append(RubricItem(id=iid, rubric_id=rid, criterion=criterion, max_score=max_score))
                    for level, descriptor, lo, hi in LEVELS:
                        rlevels.append(RubricLevel(id=f'{P}RL-{key}-{a_idx}-{i_idx}-{level}', rubric_item_id=iid,
                                                   level=level, descriptor=descriptor,
                                                   min_points=(max_score * lo).quantize(CENT),
                                                   max_points=(max_score * hi).quantize(CENT)))

        Cpmk.objects.bulk_create(cpmks)
        RpsCpmk.objects.bulk_create(list(rc_rows.values()))
        CpmkCplMap.objects.bulk_create(rc_cpl_rows)
        SubCpmk.objects.bulk_create(subcpmks)
        RpsMeeting.objects.bulk_create(meetings)
        LearningMaterial.objects.bulk_create(mats)
        MeetingSubCpmk.objects.bulk_create(msc)
        Assessment.objects.bulk_create(assessments)
        AssessmentCpmkMap.objects.bulk_create(acm)
        MeetingAssessment.objects.bulk_create(m_assess)
        Rubric.objects.bulk_create(rubrics)
        RubricItem.objects.bulk_create(ritems)
        RubricLevel.objects.bulk_create(rlevels, batch_size=200)
        TeachingAssignment.objects.bulk_create(teaching)
        out(f'struktur: 1 kurikulum, {len(CPLS)} CPL, {len(COURSES)} MK, {len(cpmks)} RC, '
            f'{len(rc_cpl_rows)} peta RC-CPL, {len(assessments)} assessment, {len(meetings)} pertemuan')

        targets = []
        for period in ('P1', 'P2'):
            set_at = PERIODS[period][2]
            for code, _ in CPLS:
                targets.append(OutcomeTarget(id=f'{P}TG-{period}-{code[-2:]}', period_id=P + period, cpl=cpl[code],
                                             cpmk=None, formula=formula, target_percent=D('75'), threshold=D('70'),
                                             set_by=owner, set_at=set_at))
            for key in (c[0] for c in COURSES if c[5] == period):
                for n in range(1, 4):
                    targets.append(OutcomeTarget(id=f'{P}TG-{period}-{key}-{n}', period_id=P + period, cpl=None,
                                                 cpmk_id=f'{P}CP-{key}-{n}', formula=formula, target_percent=D('75'),
                                                 threshold=D('70'), set_by=owner, set_at=set_at))
        OutcomeTarget.objects.bulk_create(targets)
        out(f'target: {len(targets)} outcome target pada 2 periode (8 CPL + 15 RC per periode)')

        users, students, roles, advisors, enrollments = [], [], [], [], []
        for i in range(1, n_students + 1):
            uid, sid = f'{P}US{i:03d}', f'{P}S{i:03d}'
            users.append(AppUser(id=uid, name=f'Mahasiswa KUR-2026 {i:03d}', email=f'r26.mhs{i:03d}@example.invalid',
                                 status='Active'))
            students.append(Student(id=sid, user_id=uid, cohort=cohort, nim=f'00902500{i:02d}', status='Active'))
            roles.append(UserRole(id=f'{P}UR-M{i:03d}', user_id=uid, role=role_mhs, program_id='PRG01'))
            advisors.append(StudentAdvisor(id=f'{P}ADV{i:03d}', student_id=sid, advisor=wali,
                                           starts_on='2025-08-01', ends_on=None))
            for key, *_ in COURSES:
                enrollments.append(Enrollment(id=f'{P}EN-{key}-{i:03d}', class_ref=classes[key], student_id=sid,
                                              status='Completed'))
        AppUser.objects.bulk_create(users)
        Student.objects.bulk_create(students)
        UserRole.objects.bulk_create(roles)
        StudentAdvisor.objects.bulk_create(advisors)
        Enrollment.objects.bulk_create(enrollments, batch_size=200)

        ability = {f'{P}S{i:03d}': rng.uniform(66, 97) for i in range(1, n_students + 1)}
        offsets = {c[0]: c[7] for c in COURSES}
        scores, rubric_scores = [], []
        for key, code, _n, _cr, _sem, period, _w, _off, dosen, _pra in COURSES:
            released = PERIODS[period][1]
            for i in range(1, n_students + 1):
                sid = f'{P}S{i:03d}'
                for a_idx in range(1, 5):
                    raw = ability[sid] + offsets[key] + rng.gauss(0, 5.5) + [1.5, -1.0, 2.5, -2.0][a_idx - 1]
                    raw = D(str(round(min(100.0, max(30.0, raw)), 2)))
                    scid = f'{P}SC-{key}-{i:03d}-{a_idx}'
                    scores.append(Score(id=scid, enrollment_id=f'{P}EN-{key}-{i:03d}', assessment_id=f'{P}A-{key}-{a_idx}',
                                        attempt=1, raw_score=raw, rubric_score_total=raw, status='Released',
                                        graded_by_id=dosen, released_at=released))
                    p2 = (raw * D('0.35')).quantize(CENT)
                    p3 = (raw * D('0.25')).quantize(CENT)
                    p1 = raw - p2 - p3
                    if p1 > RUBRIC_ITEMS[0][1]:
                        p2 += p1 - RUBRIC_ITEMS[0][1]
                        p1 = RUBRIC_ITEMS[0][1]
                    for i_idx, points in enumerate([p1, p2, p3], start=1):
                        rubric_scores.append(RubricScore(id=f'{P}RS-{key}-{i:03d}-{a_idx}-{i_idx}', score_id=scid,
                                                         rubric_item_id=f'{P}RI-{key}-{a_idx}-{i_idx}', points=points,
                                                         feedback='Sesuai deskriptor level rubrik'))
        Score.objects.bulk_create(scores, batch_size=300)
        RubricScore.objects.bulk_create(rubric_scores, batch_size=300)
        out(f'mahasiswa: {n_students} angkatan 2025, {len(enrollments)} enrollment, {len(scores)} nilai Released, '
            f'{len(rubric_scores)} skor rubrik')

    # ---------------------------------------------------------------- compute
    def compute(self, username):
        User = get_user_model()
        user = User.objects.filter(username=username).first() if username else User.objects.filter(is_superuser=True).order_by('date_joined').first()
        if not user:
            raise CommandError('Tidak ada login yang bisa dipakai. Buat superuser atau berikan --username.')
        profile = LoginProfile.objects.filter(user=user).first()
        if not profile:
            LoginProfile.objects.create(user=user, domain_user_id='U01')
            self.stdout.write(f'{user.username} ditautkan ke identitas domain U01 (Kaprodi Demo) agar dapat menjalankan perhitungan.')
        elif not user.is_superuser:
            raise CommandError('Login non-superuser perlu peran KAPRODI/GPM/DOSEN_PENGAMPU pada program ini.')
        done = 0
        for key, *_ in COURSES:
            try:
                run = calculate_class(user, f'{P}K-{key}')
            except (ValidationError, PermissionDenied) as exc:
                raise CommandError(f'{key}: {exc}')
            created = Achievement.objects.filter(run=run).count()
            self.stdout.write(f'  {key}: run {str(run.pk)[:8]} — {created} capaian')
            done += created
        gaps = Cqi.objects.filter(achievement__run__class_ref__id__startswith=P, status='Open').count()
        self.stdout.write(self.style.SUCCESS(
            f'Selesai: {len(COURSES)} kelas dihitung, {done} baris capaian, {gaps} CQI terbuka dari gap agregat.'))
