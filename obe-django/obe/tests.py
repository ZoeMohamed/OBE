import io
from decimal import Decimal, ROUND_HALF_UP
from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.exceptions import ValidationError, PermissionDenied
from django.test import TestCase, override_settings
from django.utils import timezone
from .models import *
from .services import (
    build_student_cpl_profile, calculate_class, close_cqi, release_score,
    imported_semester_for_period,
    measured_cpl_value, sum_weighted_course_contributions, verify_rps,
)

# Tes alur GPM lama: verifikasi otomatis (AR-33) dimatikan agar alur Submitted → GPM tetap teruji.
GPM_FLOW = override_settings(OBE_AUTO_VERIFY_RPS=False)


def legacy_rps(wb):
    """Ubah template RPS satu sheet menjadi bentuk lama (satu sheet per bagian).

    Tes lama mengisi sheet per bagian; importer tetap menerima bentuk ini, jadi tes lama
    menguji jalur bentuk lama. Bentuk satu sheet diuji di TemplateExcelBaruTests.
    """
    from openpyxl import Workbook
    from .dosen_import import RPS_SHEET, RPS_SHEETS, SECTION_MARK
    if RPS_SHEET not in wb.sheetnames:
        return wb
    sections, current, header = {}, None, None
    for row in wb[RPS_SHEET].iter_rows(values_only=True):
        first = str(row[0]).strip() if row and row[0] is not None else ''
        mark = SECTION_MARK.fullmatch(first)
        if mark:
            current, header = mark.group(1), None
            continue
        if current is None:
            continue
        if header is None:
            header = [h for h in row if h is not None]
            sections[current] = [header]
            continue
        values = list(row[:len(header)])
        if all(v in (None, '') for v in values):
            continue
        sections[current].append(values)
    out = Workbook()
    out.active.title = 'Petunjuk'
    for name in list(RPS_SHEETS) + ['Daftar_CPL']:
        ws = out.create_sheet(name)
        for values in sections.get(name, []):
            ws.append(values)
    return out


def legacy_scores(wb):
    """Ubah template nilai satu tab (nim, kode_asesmen, nilai) menjadi bentuk lebar lama."""
    from openpyxl import Workbook
    from .dosen_import import _long_header
    found = _long_header(wb['Nilai']) if 'Nilai' in wb.sheetnames else None
    if not found:
        return wb
    start, header = found
    col = {c: header.index(c) for c in ('nim', 'nama', 'kode_asesmen', 'asesmen', 'skor_maks', 'nilai')}
    codes, info, names, people = [], {}, {}, {}
    for row in wb['Nilai'].iter_rows(min_row=start + 1, values_only=True):
        nim, code = row[col['nim']], row[col['kode_asesmen']]
        if nim is None:
            continue
        if code not in codes:
            codes.append(code)
            info[code] = (row[col['asesmen']], row[col['skor_maks']])
        names[nim] = row[col['nama']]
        people.setdefault(nim, {})[code] = row[col['nilai']]
    out = Workbook()
    out.active.title = 'Petunjuk'
    ws = out.create_sheet('Nilai')
    ws.append(['nim', 'nama'] + codes)
    for nim in people:
        ws.append([nim, names[nim]] + [people[nim].get(code, '') if people[nim].get(code) is not None else '' for code in codes])
    ws = out.create_sheet('Asesmen')
    ws.append(['kode', 'nama', 'skor_maks'])
    for code in codes:
        ws.append([code, *info[code]])
    return out

@GPM_FLOW
class OBETests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        cls.admin=get_user_model().objects.create_superuser('testadmin',password='test-only-A4mQ!8x6')
        LoginProfile.objects.create(user=cls.admin,domain_user_id='U01')
        cls.student=get_user_model().objects.create_user('teststudent',password='test-only-A4mQ!8x6')
        LoginProfile.objects.create(user=cls.student,domain_user_id='US001')
        cls.teacher=get_user_model().objects.create_user('testteacher',password='test-only-A4mQ!8x6')
        LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')

    def test_seed_is_non_destructive(self):
        Course.objects.filter(pk='MK1').update(name='Edited by user')
        call_command('seed_demo',stdout=io.StringIO())
        self.assertEqual(Course.objects.get(pk='MK1').name,'Edited by user')
        self.assertEqual(Score.objects.count(),1850)

    def test_guest_redirect_and_login(self):
        self.assertEqual(self.client.get('/').status_code,302)
        self.assertContains(self.client.get('/login/'),'Masuk ke aplikasi')

    def test_admin_pages_and_all_model_lists(self):
        self.client.force_login(self.admin)
        for url in ['/','/students/','/students/2020IF001/cpl/','/classes/','/classes/K1/','/achievement/ACH1CPL3CLASS/','/cqi/','/ai/','/tables/','/evidence/EV-ACT1/','/tables/score/export/']:
            with self.subTest(url=url):self.assertEqual(self.client.get(url).status_code,200)
        for model in apps.get_app_config('obe').get_models():
            with self.subTest(model=model.__name__):self.assertEqual(self.client.get('/admin/obe/'+model._meta.model_name+'/').status_code,200)

    def test_student_scope_and_evidence(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get('/').status_code,200)
        self.assertEqual(self.client.get('/students/').status_code,200)
        self.assertEqual(self.client.get('/students/2020IF001/cpl/').status_code,200)
        self.assertEqual(self.client.get('/students/2020IF002/cpl/').status_code,404)
        self.assertEqual(self.client.get('/achievement/ACH1CPL3S001/').status_code,200)
        self.assertEqual(self.client.get('/achievement/ACH1CPL3S002/').status_code,404)
        self.assertEqual(self.client.get('/achievement/ACH1CPL3CLASS/').status_code,404)
        for url in ['/cqi/','/ai/','/tables/','/evidence/EV-ACT1/','/tables/score/export/']:
            self.assertEqual(self.client.get(url).status_code,403)
        self.assertEqual(self.client.get('/evidence/EV-RPS1/').status_code,200)

    def test_student_cpl_profile_sums_rc_contributions(self):
        profile=build_student_cpl_profile(Student.objects.get(pk='S001'))
        self.assertEqual(
            {group['code']:group['value'] for group in profile['groups']},
            {'CPL-01':Decimal('92.08'),'CPL-02':Decimal('90.79'),'CPL-03':Decimal('89.29')},
        )
        cpl_1=next(group for group in profile['groups'] if group['code']=='CPL-01')
        self.assertEqual(cpl_1['courses'][0]['rcs'][0]['contribution'],Decimal('83.70'))
        self.assertEqual(cpl_1['courses'][0]['course_factor'],Decimal('.1'))
        self.assertTrue(all(
            sum(rc['weight'] for rc in course['rcs'])==Decimal('1')
            for group in profile['groups'] for course in group['courses']
        ))
        self.assertEqual(profile['average'],Decimal('90.72'))

    def test_course_contributions_are_summed_without_second_average(self):
        value,rows=sum_weighted_course_contributions([
            {'mk_cpl_score':Decimal('74'),'raw_course_weight':Decimal('.7')},
            {'mk_cpl_score':Decimal('84'),'raw_course_weight':Decimal('.3')},
        ],Decimal('1'))
        self.assertEqual(value,Decimal('77.00000000'))
        self.assertEqual(sum(row['final_contribution'] for row in rows),Decimal('77'))
        equal_value,equal_rows=sum_weighted_course_contributions([
            {'mk_cpl_score':Decimal('74'),'raw_course_weight':Decimal('.7')},
            {'mk_cpl_score':Decimal('84'),'raw_course_weight':Decimal('.7')},
        ],Decimal('1.4'))
        self.assertEqual(equal_value,Decimal('79.00000000'))
        self.assertEqual([row['course_factor'] for row in equal_rows],[Decimal('.5'),Decimal('.5')])

    def test_dashboard_radar_defaults_to_latest_period_and_filters(self):
        self.client.force_login(self.admin)
        response=self.client.get('/?cohort=COH6')
        self.assertContains(response,'Radar CPL')
        self.assertEqual(response.context['selected']['period'],'P12')
        # Radar agregat memakai satuan yang sama dengan radar mahasiswa:
        # rata-rata nilai CPL 0..100, dibandingkan ambang kelulusan individu.
        self.assertEqual(
            {point['code']:point['value'] for point in response.context['radar_points']},
            {'CPL-01':81.95,'CPL-02':79.39,'CPL-03':76.11},
        )
        # Radar mempertahankan rumus SUM kontribusi MK. Garis minimum memakai
        # threshold CPL resmi 70, sehingga pada coverage 50 batasnya 35.
        self.assertEqual(response.context['radar_data']['values'],[40.97,39.7,38.06])
        self.assertEqual(response.context['radar_data']['ceiling'],[50.0,50.0,50.0])
        self.assertEqual(response.context['radar_data']['minimum'],[35.0,35.0,35.0])
        self.assertEqual(
            [point['attainment_percent'] for point in response.context['radar_points']],
            [80.0,70.0,60.0],
        )
        self.assertEqual(
            [point['cohort_target'] for point in response.context['radar_points']],
            [75.0,75.0,75.0],
        )
        self.assertContains(response,'SUM kontribusi MK')
        self.assertEqual(response.context['radar_observations'],30)
        filtered=self.client.get('/?cohort=COH1&period=P1')
        self.assertEqual(
            {point['code']:point['value'] for point in filtered.context['radar_points']},
            {'CPL-01':74.98,'CPL-02':73.67,'CPL-03':71.98},
        )
        self.assertEqual(filtered.context['radar_gaps'],0)
        self.assertEqual(filtered.context['radar_observations'],30)
        self.assertEqual(
            [(row['attained'],row['valid']) for row in filtered.context['breakdown']],
            [(6,10),(6,10),(5,10)],
        )
        # Matriks dan dashboard berbagi kontrak waktu. Keduanya harus memilih
        # periode terbaru yang sama, termasuk bila query period dikirim kosong.
        matrix=self.client.get('/matriks/?cohort=COH6')
        self.assertEqual(matrix.context['selected']['period'],'P12')
        blank=self.client.get('/?cohort=COH6&period=')
        self.assertEqual(blank.context['selected']['period'],'P12')

    def test_cpl_pages_require_cohort_before_showing_data(self):
        self.client.force_login(self.admin)
        dashboard=self.client.get('/')
        matrix=self.client.get('/matriks/')
        for response in (dashboard,matrix):
            self.assertEqual(response.status_code,200)
            self.assertTrue(response.context['requires_cohort'])
            self.assertEqual(response.context['radar_points'],[])
            self.assertContains(response,'Pilih angkatan terlebih dahulu')

    def test_recompute_preserves_history_excludes_draft(self):
        run=calculate_class(self.teacher,'K1')
        a=Achievement.objects.get(run=run,scope='Class',target_ref__cpl_id='CPL3')
        self.assertEqual(a.value,Decimal(60));self.assertEqual(a.valid_count,10)
        self.assertEqual(Achievement.objects.get(pk='ACH1CPL3CLASS').value,60)
        self.assertFalse(Achievement.objects.filter(run=run,student_id='S011').exists())
        self.assertTrue(Cqi.objects.filter(achievement=a,status='Open').exists())
        call_command('check_demo',stdout=io.StringIO())

    def test_release_creates_audit_and_cannot_repeat(self):
        release_score(self.teacher,'SC61-S061-1')
        self.assertEqual(Score.objects.get(pk='SC61-S061-1').status,'Released')
        self.assertTrue(AuditLog.objects.filter(score_id='SC61-S061-1',action='ReleaseScore').exists())
        with self.assertRaises(ValidationError):release_score(self.teacher,'SC61-S061-1')

    def test_bad_rubric_rolls_back_release(self):
        RubricScore.objects.filter(score_id='SC61-S061-1').update(points=1)
        with self.assertRaises(ValidationError):release_score(self.teacher,'SC61-S061-1')
        self.assertEqual(Score.objects.get(pk='SC61-S061-1').status,'Draft')

    def test_student_cannot_recalculate(self):
        with self.assertRaises(PermissionDenied):calculate_class(self.student,'K1')

    def test_maker_verifier_separated(self):
        Rps.objects.filter(pk='RPS1').update(status='Submitted',author_id='U01',verified_by_id=None,verified_at=None)
        with self.assertRaises(ValidationError):verify_rps(self.admin,'RPS1')

    def test_rps_valid_verification(self):
        Rps.objects.filter(pk='RPS1').update(status='Submitted',verified_by_id=None,verified_at=None)
        verify_rps(self.admin,'RPS1')
        self.assertEqual(Rps.objects.get(pk='RPS1').status,'Verified')

    def test_cqi_missing_verification_blocks_closure(self):
        Cqi.objects.filter(pk='CQI1').update(status='Open',closed_at=None)
        with self.assertRaises(ValidationError):close_cqi(self.admin,'CQI1')

    def test_cqi_valid_closure(self):
        user=get_user_model().objects.create_user('gpmtest')
        LoginProfile.objects.create(user=user,domain_user_id='U03')
        Cqi.objects.filter(pk='CQI1').update(status='Open',closed_at=None)
        close_cqi(user,'CQI1')
        self.assertEqual(Cqi.objects.get(pk='CQI1').status,'Closed')


class RadarSeedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        cls.admin=get_user_model().objects.create_superuser(
            'radaradmin',password='test-only-A4mQ!8x6'
        )
        LoginProfile.objects.create(user=cls.admin,domain_user_id='U01')
        call_command(
            'seed_radar',students=3,seed=20260915,username='radaradmin',
            stdout=io.StringIO(),
        )

    def test_rich_seed_builds_multi_course_student_profile(self):
        profile=build_student_cpl_profile(Student.objects.get(pk='R26-S001'))
        self.assertEqual(profile['run_count'],10)
        self.assertEqual(len(profile['groups']),8)
        self.assertEqual(profile['warnings'],[])
        self.assertTrue(all(Decimal('0')<=group['value']<=Decimal('100') for group in profile['groups']))

    def test_cpl_01_demonstrates_140_percent_raw_weight_as_two_50_percent_factors(self):
        profile=build_student_cpl_profile(Student.objects.get(pk='R26-S001'))
        cpl_1=next(group for group in profile['groups'] if group['code']=='CPL-01')
        self.assertEqual([row['course'].code for row in cpl_1['courses']],['IF211','IF213'])
        self.assertEqual([row['raw_course_weight_percent'] for row in cpl_1['courses']],[Decimal('70.00')]*2)
        self.assertEqual([row['weight_total_percent'] for row in cpl_1['courses']],[Decimal('140.00')]*2)
        self.assertEqual([row['course_factor_percent'] for row in cpl_1['courses']],[Decimal('50.00')]*2)
        # Metode poin: nilai CPL adalah normalisasi 0..100 dari poin yang
        # diraih terhadap paket poin MK yang terukur.
        self.assertEqual(cpl_1['value'],(
            sum(row['earned_points'] for row in cpl_1['courses'])
            /cpl_1['measured_points']*100
        ).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
        for row in cpl_1['courses']:
            self.assertEqual(row['mk_cpl_score'],sum(rc['contribution'] for rc in row['rcs']))

    def test_measured_cpl_value_divides_points_by_measured_factor(self):
        # 50% + 30% sudah keluar: (42.62 + 23.59) / 80%.
        self.assertEqual(
            measured_cpl_value([Decimal('42.62'),Decimal('23.59')],[Decimal('.5'),Decimal('.3')],Decimal('1')),
            (Decimal('82.76'),Decimal('80.00')),
        )
        self.assertEqual(
            measured_cpl_value([Decimal('24.50')],[Decimal('.3')],Decimal('1')),
            (Decimal('81.67'),Decimal('30.00')),
        )
        # Bobot mentah 70 + 70 dari total 140: lengkap, jadi tetap SUM biasa.
        self.assertEqual(
            measured_cpl_value([Decimal('42.62'),Decimal('39.32')],[Decimal('.7'),Decimal('.7')],Decimal('1.4')),
            (Decimal('81.94'),Decimal('100.00')),
        )
        self.assertEqual(measured_cpl_value([],[],Decimal('1')),(None,Decimal('0.00')))

    def test_full_results_keep_plain_sum_and_half_up_rounding(self):
        profile=build_student_cpl_profile(Student.objects.get(pk='R26-S001'))
        for group in profile['groups']:
            self.assertEqual(group['coverage_percent'],Decimal('100.00'))
            self.assertEqual(group['pending_courses'],[])
            self.assertEqual(group['value'],(
                group['points_total']/group['measured_points']*100
            ).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
            for row in group['courses']:
                # Metode II: tiap CPMK memegang poin sendiri; poin MK adalah
                # jumlah poin yang diraih seluruh CPMK-nya.
                self.assertEqual(
                    row['earned_points'],
                    sum(rc['earned'] for rc in row['rcs']),
                )
                self.assertEqual(
                    sum(rc['points'] for rc in row['rcs']),row['course_points'])
                for rc in row['rcs']:
                    self.assertEqual(
                        rc['earned'],
                        (rc['score']/100*rc['points']).quantize(
                            Decimal('.01'),rounding=ROUND_HALF_UP),
                    )
                self.assertEqual(row['final_contribution'],row['earned_points'])

    def test_pending_course_is_excluded_from_cpl_divisor(self):
        student=Student.objects.get(pk='R26-S001')
        before={group['code']:group for group in build_student_cpl_profile(student)['groups']}
        # Simulasikan satu MK yang nilainya belum keluar.
        CalculationRun.objects.filter(
            class_ref__id__startswith='R26-',class_ref__curriculum_course__course__code='IF224'
        ).update(status='Running')
        profile=build_student_cpl_profile(student)
        affected=[group for group in profile['groups'] if group['pending_courses']]
        self.assertTrue(affected)
        for group in profile['groups']:
            if not group['pending_courses']:
                self.assertEqual(group['value'],before[group['code']]['value'])
                continue
            self.assertEqual([item['course'].code for item in group['pending_courses']],['IF224'])
            factor_sum=sum(row['course_factor'] for row in group['courses'])
            self.assertLess(group['coverage_percent'],Decimal('100'))
            self.assertEqual(group['value'],(
                group['points_total']/group['measured_points']*100
            ).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
            self.assertNotEqual(group['value'],group['points_total'])
            self.assertLessEqual(group['value'],Decimal('100'))
            self.assertTrue(any(group['code'] in warning and 'IF224' in warning for warning in profile['warnings']))


class ImportedDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        cls.admin=get_user_model().objects.create_superuser(
            'import-admin',password='test-only-A4mQ!8x6',
        )
        LoginProfile.objects.create(user=cls.admin,domain_user_id='U01')
        dataset=ImportedDataset.objects.create(
            id='IMP-TEST',curriculum_id='CUR1',cohort_id='COH1',
            source_name='fixture.xlsx',source_sha256='a'*64,
            imported_at=timezone.now(),status='Active',threshold=60,
            target_percent=None,notes='test',
        )
        course_map=ImportedCourseCplMap.objects.create(
            id='IMP-MAP',dataset=dataset,class_ref_id='K1',cpl_id='CPL1',
            raw_weight=3,source_sheet='MK1',
        )
        result=ImportedCourseResult.objects.create(
            id='IMP-RESULT',dataset=dataset,class_ref_id='K1',student_id='S001',
            final_score=80,source_sheet='MK1',source_row=4,
        )
        measurement=ImportedCplMeasurement.objects.create(
            id='IMP-MEASURE',dataset=dataset,period_id='P1',student_id='S001',
            cpl_id='CPL1',value=80,weighted_points=Decimal('2.4'),
            measured_weight=3,expected_weight=3,coverage_percent=100,
            threshold=60,status='Achieved',
        )
        ImportedCplSource.objects.create(
            id='IMP-SOURCE',measurement=measurement,course_result=result,
            course_map=course_map,coefficient=1,contribution=80,
        )

    def test_imported_dataset_is_default_and_recomputed_from_db_sources(self):
        self.client.force_login(self.admin)
        response=self.client.get('/?cohort=COH1')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['selected']['source'],'IMP-TEST')
        self.assertEqual(response.context['selected']['period'],'P1')
        self.assertEqual(response.context['radar_points'][0]['code'],'CPL-01')
        self.assertEqual(response.context['radar_points'][0]['value'],80.0)
        self.assertEqual(response.context['radar_points'][0]['nilai_bobot'],2.4)
        self.assertEqual(response.context['radar_points'][0]['max_bobot'],3.0)
        self.assertEqual(response.context['radar_points'][0]['coverage_percent'],100.0)
        self.assertEqual(response.context['radar_data']['values'],[80.0])
        self.assertEqual(response.context['radar_data']['ceiling'],[100])
        self.assertContains(response,'fixture.xlsx')
        # Pemilih sumber kini tersedia: dataset impor tetap DEFAULT, tetapi
        # pengguna boleh berpindah ke snapshot CPMK resmi lewat dropdown.
        self.assertContains(response,'name="source"')

    def test_source_query_switches_dataset_and_falls_back_safely(self):
        self.client.force_login(self.admin)
        # 'official' memindahkan layar ke snapshot CPMK resmi.
        response=self.client.get('/?cohort=COH1&source=official&period=P1')
        self.assertEqual(response.status_code,200)
        self.assertIsNone(response.context['active_dataset'])
        self.assertEqual(response.context['selected']['source'],'official')
        # Sumber yang tidak dikenal tidak boleh error; kembali ke dataset aktif.
        response=self.client.get('/?cohort=COH1&source=TIDAK-ADA&period=P1')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['selected']['source'],'IMP-TEST')

    def test_cohort_picker_marks_angkatan_outside_selected_source(self):
        """Angkatan di luar sumber data harus terbaca kosong sebelum diklik."""
        self.client.force_login(self.admin)
        response=self.client.get('/')
        self.assertTrue(response.context['requires_cohort'])
        tersedia={item['obj'].id:item['available'] for item in response.context['cohorts']}
        # Dataset IMP-TEST hanya memuat COH1; angkatan lain tidak boleh
        # tampil seolah punya data.
        self.assertTrue(tersedia['COH1'])
        self.assertFalse(tersedia['COH2'])
        self.assertIn('Sumber data ini memuat angkatan 2020',response.context['empty_hint'])
        # Kalau angkatan luar tetap dipilih, sebutkan cakupan sumbernya,
        # jangan tampilkan panel kosong tanpa keterangan.
        response=self.client.get('/?cohort=COH2')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['radar_points'],[])
        self.assertIn('hanya memuat angkatan 2020',response.context['empty_hint'])

    def test_other_filters_stay_locked_until_angkatan_is_chosen(self):
        """Urutan filter: angkatan dulu, aspek lain menyusul."""
        import re
        def medan(html):
            awal=html.find('filter-form-v2')
            potongan=html[awal:html.find('</form>',awal)]
            return {m.group(1):('disabled' in m.group(0))
                for m in re.finditer(r'<select[^>]*name="(\w+)"[^>]*>',potongan)}
        self.client.force_login(self.admin)
        terkunci=medan(self.client.get('/').content.decode())
        # Angkatan dan pemilih dataset tetap bisa disentuh; dataset perlu
        # terbuka karena ia yang menentukan angkatan mana yang ada isinya.
        self.assertFalse(terkunci['cohort'])
        self.assertFalse(terkunci.get('source',False))
        for medan_terkunci in ('period','curriculum','course'):
            self.assertTrue(terkunci[medan_terkunci],medan_terkunci)
        # Setelah angkatan dipilih, semuanya terbuka.
        terbuka=medan(self.client.get('/?cohort=COH1').content.decode())
        for nama in ('cohort','period','curriculum','course'):
            self.assertFalse(terbuka[nama],nama)

    def test_workbook_semester_counts_genap_inside_the_same_academic_year(self):
        """Feb--Juli masih tahun akademik yang dibuka Agustus tahun sebelumnya."""
        from datetime import date
        def smt(tahun,bulan,angkatan=2022):
            return imported_semester_for_period(
                Period(id='X',code='X',starts_on=date(tahun,bulan,1)),angkatan)
        # Angkatan 2022 masuk Agustus 2022.
        self.assertEqual(smt(2022,8),1)   # 2022/2023 GANJIL
        self.assertEqual(smt(2023,2),2)   # 2022/2023 GENAP -- dulu salah jadi 4
        self.assertEqual(smt(2023,8),3)   # 2023/2024 GANJIL
        self.assertEqual(smt(2024,2),4)   # 2023/2024 GENAP -- dulu salah jadi 6
        self.assertEqual(smt(2024,8),5)
        self.assertEqual(smt(2025,2),6)
        # Tanggal hilang tidak ditebak.
        self.assertIsNone(imported_semester_for_period(
            Period(id='X',code='X',starts_on=None),2022))

    def test_dashboard_radar_offers_semester_and_akumulasi(self):
        """Radar dashboard punya kendali semester, bukan cuma halaman matriks."""
        self.client.force_login(self.admin)
        context=self.client.get('/?cohort=COH1').context
        self.assertTrue(context['selected']['semester_enabled'])
        self.assertTrue(context['selected']['period_enabled'])
        # Semester menggantikan periode, tidak menumpuk.
        context=self.client.get('/?cohort=COH1&semester=1&period=P1').context
        self.assertEqual(context['selected']['semester'],'1')
        self.assertEqual(context['selected']['period'],'')
        # Halaman matriks tidak lagi punya perilaku waktu tersembunyi yang
        # berbeda dari dashboard.
        matrix=self.client.get('/matriks/?cohort=COH1&semester=1&period=P1').context
        self.assertEqual(matrix['selected']['semester'],'1')
        self.assertEqual(matrix['selected']['period'],'')
        self.assertTrue(matrix['selected']['period_enabled'])

    def test_imported_filter_combinations_share_one_time_contract(self):
        """Period, semester, AKM, cumulative and MK compose predictably."""
        # Tambahkan satu offering semester 2 pada dataset fixture. Test ini
        # sengaja memakai satu mahasiswa yang sama agar hasil gabungan dapat
        # diverifikasi tepat: (80*3 + 50*2) / (3+2) = 68.
        dataset=ImportedDataset.objects.get(pk='IMP-TEST')
        course_map=ImportedCourseCplMap.objects.create(
            id='IMP-MAP-2',dataset=dataset,class_ref_id='K6',cpl_id='CPL1',
            raw_weight=2,source_sheet='MK6',
        )
        result=ImportedCourseResult.objects.create(
            id='IMP-RESULT-2',dataset=dataset,class_ref_id='K6',student_id='S001',
            final_score=50,source_sheet='MK6',source_row=4,
        )
        measurement=ImportedCplMeasurement.objects.create(
            id='IMP-MEASURE-2',dataset=dataset,period_id='P2',student_id='S001',
            cpl_id='CPL1',value=50,weighted_points=Decimal('1'),
            measured_weight=2,expected_weight=2,coverage_percent=100,
            threshold=60,status='Not Achieved',
        )
        ImportedCplSource.objects.create(
            id='IMP-SOURCE-2',measurement=measurement,course_result=result,
            course_map=course_map,coefficient=1,contribution=50,
        )
        self.client.force_login(self.admin)

        def context(path='/',**query):
            query={'cohort':'COH1','source':'IMP-TEST',**query}
            return self.client.get(path,query).context

        # Per periode kosong/default = periode terbaru, bukan seluruh riwayat.
        for path in ('/','/matriks/'):
            latest=context(path,mode='period',period='')
            self.assertEqual(latest['selected']['period'],'P2')
            self.assertEqual(latest['period_count'],1)
            self.assertEqual(latest['radar_points'][0]['value'],50.0)

        semester_1=context(semester='1')
        semester_2=context(semester='2')
        akm_2=context(semester='2',akm='1')
        cumulative=context(mode='cumulative')
        self.assertEqual(semester_1['selected']['period'],'')
        self.assertEqual(semester_1['radar_points'][0]['value'],80.0)
        self.assertEqual(semester_2['radar_points'][0]['value'],50.0)
        self.assertEqual(akm_2['radar_points'][0]['value'],68.0)
        self.assertEqual(cumulative['radar_points'][0]['value'],68.0)

        # MK menyempitkan subset yang sama; ia tidak mengubah rumus atau
        # memasukkan offering dari semester/periode lain.
        only_mk1=context(mode='cumulative',course='MK1')
        only_mk6=context(mode='cumulative',course='MK6')
        self.assertEqual(only_mk1['radar_points'][0]['value'],80.0)
        self.assertEqual(only_mk6['radar_points'][0]['value'],50.0)
        empty=context(period='P1',course='MK6')
        self.assertEqual(empty['radar_points'],[])

    def test_matrix_uses_raw_excel_points(self):
        self.client.force_login(self.admin)
        response=self.client.get('/matriks/?cohort=COH1')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['paket_total'],3.0)
        self.assertEqual(response.context['matrix_rows'][0]['poin'],2.4)
        self.assertEqual(response.context['matrix_rows'][0]['paket'],3.0)
        self.assertEqual(response.context['matrix_rows'][0]['minimal'],1.8)
        self.assertEqual(response.context['matrix_rows'][0]['normalized'],80.0)
        self.assertEqual(response.context['matrix_rows'][0]['sel'][0]['v'],2.4)
        self.assertEqual(response.context['pass_threshold'],Decimal('60'))
        self.assertContains(response,'Ambang lulus 60/100')
        self.assertContains(response,'LULUS')

    def test_matrix_search_and_pass_filter_narrow_the_rows(self):
        """Matriks bisa dicari per NIM/nama dan disaring lulus / tidak lulus."""
        self.client.force_login(self.admin)
        semua=self.client.get('/matriks/?cohort=COH1').context
        self.assertEqual(len(semua['matrix_rows']),semua['matrix_total'])
        self.assertEqual(
            semua['matrix_pass_count']+semua['matrix_fail_count'],semua['matrix_total'])
        self.assertFalse(semua['matrix_filtered'])
        contoh=semua['matrix_rows'][0]
        # Pencarian NIM mempersempit ke satu baris dan tidak mengubah total.
        dicari=self.client.get('/matriks/?cohort=COH1&q='+contoh['nim']).context
        self.assertEqual([r['nim'] for r in dicari['matrix_rows']],[contoh['nim']])
        self.assertEqual(dicari['matrix_total'],semua['matrix_total'])
        self.assertTrue(dicari['matrix_filtered'])
        # Nama dicari tanpa peduli huruf besar/kecil.
        self.assertTrue(self.client.get(
            '/matriks/?cohort=COH1&q='+contoh['nama'].lower()).context['matrix_rows'])
        # Saringan status hanya menyisakan baris dengan status itu.
        for nilai,gap in (('lulus',False),('tidak',True)):
            hasil=self.client.get('/matriks/?cohort=COH1&status='+nilai).context['matrix_rows']
            self.assertTrue(all(row['gap'] is gap for row in hasil),nilai)
        # Status yang tidak dikenal diabaikan, bukan bikin error.
        bebas=self.client.get('/matriks/?cohort=COH1&status=ngawur').context
        self.assertEqual(bebas['matrix_status'],'')
        self.assertEqual(len(bebas['matrix_rows']),semua['matrix_total'])

    def test_matrix_sorting_orders_rows_and_keeps_untaken_courses_last(self):
        """Tabel bisa diurut; MK yang tidak diambil tidak ikut naik-turun."""
        self.client.force_login(self.admin)
        def urut(**q):
            sisip='&'.join(f'{k}={v}' for k,v in q.items())
            return self.client.get('/matriks/?cohort=COH1&'+sisip).context
        naik=urut(sort='poin',dir='asc')['matrix_rows']
        turun=urut(sort='poin',dir='desc')['matrix_rows']
        self.assertEqual([r['poin'] for r in naik],sorted(r['poin'] for r in naik))
        self.assertEqual([r['poin'] for r in turun],
            sorted((r['poin'] for r in turun),reverse=True))
        # Nama diurut tanpa peduli huruf besar/kecil.
        nama=[r['nama'].casefold() for r in urut(sort='nama')['matrix_rows']]
        self.assertEqual(nama,sorted(nama))
        # Kolom MK: sel kosong selalu di bawah, arah apa pun.
        for arah in ('asc','desc'):
            baris=urut(sort='mk:0',dir=arah)['matrix_rows']
            nilai=[r['sel'][0]['v'] for r in baris]
            kosong=[i for i,v in enumerate(nilai) if v is None]
            if kosong:
                self.assertEqual(kosong,list(range(len(nilai)-len(kosong),len(nilai))),arah)
        # Parameter ngawur tidak bikin error dan kembali ke urutan NIM.
        aman=urut(sort='../../etc/passwd',dir='drop')
        self.assertEqual(aman['matrix_sort'],'nim')
        self.assertEqual(aman['matrix_dir'],'asc')
        self.assertEqual([r['nim'] for r in aman['matrix_rows']],
            sorted(r['nim'] for r in aman['matrix_rows']))
        # Indeks MK di luar jangkauan juga ditolak.
        self.assertEqual(urut(sort='mk:9999')['matrix_sort'],'nim')

    def test_matrix_marks_score_below_threshold_with_red_text(self):
        ImportedCourseResult.objects.filter(pk='IMP-RESULT').update(final_score=50)
        self.client.force_login(self.admin)
        response=self.client.get('/matriks/?cohort=COH1')
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'TIDAK LULUS')
        self.assertContains(response,'matrix-pass-status fail')

    def test_course_not_taken_is_not_treated_as_zero_mark(self):
        ImportedCourseCplMap.objects.create(
            id='IMP-MAP-MISSING',dataset_id='IMP-TEST',class_ref_id='K2',
            cpl_id='CPL1',raw_weight=3,source_sheet='MK2',
        )
        self.client.force_login(self.admin)
        response=self.client.get('/?cohort=COH1')
        point=response.context['radar_points'][0]
        self.assertEqual(point['nilai_bobot'],2.4)
        self.assertEqual(point['max_bobot'],3.0)
        self.assertEqual(point['coverage_percent'],50.0)
        self.assertEqual(point['value'],80.0)


@GPM_FLOW
class DosenFlowTests(TestCase):
    """Alur Dosen Pengampu K-07..K-13 lewat halaman kelas K66 (RPS66 Draft dari seed)."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.teacher=User.objects.create_user('flowdosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('flowgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.student=User.objects.create_user('flowmhs')
        LoginProfile.objects.create(user=cls.student,domain_user_id=Student.objects.get(nim='2026IF001').user_id)

    def _download(self,user,kind):
        from openpyxl import load_workbook
        self.client.force_login(user)
        response=self.client.get(f'/classes/K66/template/{kind}/')
        self.assertEqual(response.status_code,200)
        wb=load_workbook(io.BytesIO(response.content))
        return legacy_rps(wb) if kind=='rps' else legacy_scores(wb)

    def _upload(self,user,aksi,wb):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buffer=io.BytesIO();wb.save(buffer)
        self.client.force_login(user)
        return self.client.post('/classes/K66/aksi/',{'aksi':aksi,'berkas':SimpleUploadedFile('berkas.xlsx',buffer.getvalue())},follow=True)

    def _press(self,user,aksi):
        self.client.force_login(user)
        return self.client.post('/classes/K66/aksi/',{'aksi':aksi},follow=True)

    @staticmethod
    def _set(ws,row,column,value):
        header=[c.value for c in ws[1]]
        ws.cell(row=row,column=header.index(column)+1,value=value)

    def _verified_v2(self):
        self._upload(self.teacher,'impor_rps',self._download(self.teacher,'rps'))
        self._press(self.teacher,'ajukan_rps')
        self._press(self.gpm,'verifikasi_rps')
        return Rps.objects.get(class_ref_id='K66',version=2)

    def test_full_flow_from_rps_upload_to_cpl_value(self):
        wb=self._download(self.teacher,'rps')
        self.assertEqual(wb.sheetnames,['Petunjuk','RPS','Pertemuan','CPMK','CPMK_CPL','Asesmen','Asesmen_CPMK','Daftar_CPL'])  # bentuk lama via legacy_rps
        response=self._upload(self.teacher,'impor_rps',wb)
        self.assertContains(response,'RPS versi 2 tersimpan sebagai Draft')
        rps=Rps.objects.get(class_ref_id='K66',version=2)
        self.assertEqual((rps.status,rps.author_id),('Draft','U02'))
        self.assertEqual(RpsMeeting.objects.filter(rps=rps).count(),16)
        self.assertEqual(set(RpsCpmk.objects.filter(rps=rps).values_list('cpmk_id',flat=True)),{'CP6-1','CP6-2'})
        self.assertEqual(CpmkCplMap.objects.filter(rps_cpmk__rps=rps).count(),6)
        self.assertEqual(Assessment.objects.filter(rps=rps,status='Published').count(),3)

        self._press(self.teacher,'ajukan_rps')
        rps.refresh_from_db();self.assertEqual(rps.status,'Submitted');self.assertIsNotNone(rps.submitted_at)
        self.assertTrue(AuditLog.objects.filter(rps=rps,action='SubmitRPS').exists())
        response=self._press(self.teacher,'verifikasi_rps')
        self.assertContains(response,'tidak berwenang')
        self._press(self.gpm,'verifikasi_rps')
        rps.refresh_from_db();self.assertEqual((rps.status,rps.verified_by_id),('Verified','U03'))

        wb=self._download(self.teacher,'nilai');ws=wb['Nilai']
        self.assertEqual([c.value for c in ws[1]],['nim','nama','A1','A2','A3'])
        for row in range(2,ws.max_row+1):
            first=ws.cell(row=row,column=1).value=='2026IF001'
            for column,value in zip(('A1','A2','A3'),(94,92,90) if first else (50,50,50)):self._set(ws,row,column,value)
        response=self._upload(self.teacher,'impor_nilai',wb)
        self.assertContains(response,'30 baru')
        self.assertEqual(Score.objects.filter(assessment__rps=rps,status='Draft').count(),30)

        self._press(self.teacher,'rilis_nilai')
        self.assertEqual(Score.objects.filter(assessment__rps=rps,status='Released').count(),30)
        response=self._press(self.teacher,'hitung')
        self.assertContains(response,'Capaian kelas dihitung')
        student=Student.objects.get(nim='2026IF001')
        cpl=Achievement.objects.get(run__class_ref_id='K66',scope='Student',student=student,target_ref__cpl__code='CPL-01')
        self.assertEqual(cpl.value,Decimal('92.7'))
        cpmk=Achievement.objects.get(run__class_ref_id='K66',scope='Student',student=student,target_ref__cpmk__code='CPMK-1')
        self.assertEqual(cpmk.value,Decimal('93'))
        page=self.client.get('/classes/K66/')
        self.assertContains(page,'Hasil perhitungan');self.assertContains(page,'✓ 6. Capaian dihitung')

    def test_rps_import_rejects_bad_weights_and_unapproved_cpl(self):
        wb=self._download(self.teacher,'rps')
        self._set(wb['Asesmen'],2,'bobot',0.1)
        self._set(wb['CPMK_CPL'],2,'kode_cpl','CPL-99')
        response=self._upload(self.teacher,'impor_rps',wb)
        self.assertContains(response,'Impor ditolak')
        self.assertContains(response,'Jumlah bobot asesmen harus 1; sekarang 0.9')
        self.assertContains(response,'tidak punya bobot Approved untuk mata kuliah ini')
        self.assertFalse(Rps.objects.filter(class_ref_id='K66',version=2).exists())

    def test_incomplete_draft_cannot_be_submitted(self):
        response=self._press(self.teacher,'ajukan_rps')
        self.assertContains(response,'Jumlah bobot assessment Published harus 1.')
        self.assertEqual(Rps.objects.get(pk='RPS66').status,'Draft')

    def test_scores_wait_for_verification_and_stay_in_range(self):
        self.client.force_login(self.teacher)
        response=self.client.get('/classes/K66/template/nilai/',follow=True)
        self.assertContains(response,'setelah RPS diverifikasi')
        rps=self._verified_v2()
        wb=self._download(self.teacher,'nilai')
        self._set(wb['Nilai'],2,'A1',150)
        response=self._upload(self.teacher,'impor_nilai',wb)
        self.assertContains(response,'skor harus 0–100')
        self.assertFalse(Score.objects.filter(assessment__rps=rps).exists())

    def test_release_is_all_or_nothing(self):
        rps=self._verified_v2()
        wb=self._download(self.teacher,'nilai')
        for row in range(2,wb['Nilai'].max_row+1):
            for column in ('A1','A2','A3'):self._set(wb['Nilai'],row,column,80)
        self._upload(self.teacher,'impor_nilai',wb)
        RubricScore.objects.filter(score__assessment__rps=rps).order_by('id').first().__class__.objects.filter(
            pk=RubricScore.objects.filter(score__assessment__rps=rps).order_by('id').first().pk).update(points=1)
        response=self._press(self.teacher,'rilis_nilai')
        self.assertContains(response,'Tidak ada nilai yang dirilis')
        self.assertFalse(Score.objects.filter(assessment__rps=rps,status='Released').exists())

    def test_student_sees_class_but_cannot_act(self):
        self.client.force_login(self.student)
        page=self.client.get('/classes/K66/')
        self.assertEqual(page.status_code,200);self.assertNotContains(page,'Unggah RPS')
        self.assertEqual(self.client.get('/classes/K66/template/rps/').status_code,403)
        response=self._press(self.student,'ajukan_rps')
        self.assertContains(response,'tidak berwenang')
        self.assertEqual(Rps.objects.get(pk='RPS66').status,'Draft')


class KaprodiFlowTests(TestCase):
    """Alur Kaprodi K-01..K-06 lewat menu Kurikulum, ditambah perbaikan H01."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('flowkaprodi');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('flowdosen-k');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('flowgpm-k');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.student=User.objects.create_user('flowmhs-k');LoginProfile.objects.create(user=cls.student,domain_user_id='US001')

    def _imported_two_students(self):
        dataset=ImportedDataset.objects.create(
            id='IMP-H01',curriculum_id='CUR1',cohort_id='COH1',
            source_name='h01.xlsx',source_sha256='b'*64,
            imported_at=timezone.now(),status='Active',threshold=60,
            target_percent=None,notes='test',
        )
        course_map=ImportedCourseCplMap.objects.create(
            id='H01-MAP',dataset=dataset,class_ref_id='K1',cpl_id='CPL1',
            raw_weight=3,source_sheet='MK1',
        )
        for sid,score in (('S001',80),('S002',40)):
            result=ImportedCourseResult.objects.create(
                id=f'H01-RES-{sid}',dataset=dataset,class_ref_id='K1',student_id=sid,
                final_score=score,source_sheet='MK1',source_row=4,
            )
            measurement=ImportedCplMeasurement.objects.create(
                id=f'H01-MEA-{sid}',dataset=dataset,period_id='P1',student_id=sid,
                cpl_id='CPL1',value=score,weighted_points=Decimal(score*3)/100,
                measured_weight=3,expected_weight=3,coverage_percent=100,
                threshold=60,status='Achieved' if score>=60 else 'Not Achieved',
            )
            ImportedCplSource.objects.create(
                id=f'H01-SRC-{sid}',measurement=measurement,course_result=result,
                course_map=course_map,coefficient=1,contribution=score,
            )

    def test_12_student_sees_only_own_row_in_imported_matrix(self):
        self._imported_two_students()
        query='/matriks/?cohort=COH1&source=IMP-H01&mode=cumulative'
        self.client.force_login(self.student)
        context=self.client.get(query).context
        self.assertEqual([row['nim'] for row in context['matrix_rows']],['2020IF001'])
        # Agregat radar juga hanya dari data mahasiswa itu sendiri.
        self.assertEqual(context['radar_points'][0]['value'],80.0)
        self.client.force_login(self.kaprodi)
        context=self.client.get(query).context
        self.assertEqual(len(context['matrix_rows']),2)
        self.assertEqual(context['radar_points'][0]['value'],60.0)

    # ------------------------------------------------------------ K-01..K-06

    TABLES=(Curriculum,Course,CurriculumCourse,Cpl,CourseCplMap)

    @staticmethod
    def _frame(code='KUR-UJI',version=1,courses=None,cpls=None,weights=None,points=144):
        from openpyxl import Workbook
        wb=Workbook();wb.active.title='Petunjuk'
        def sheet(name,header,rows):
            ws=wb.create_sheet(name);ws.append(header)
            for row in rows:ws.append(row)
        sheet('Kurikulum',['kode','versi','anggaran_poin'],[[code,version,points]])
        sheet('MataKuliah',['kode','nama','sks','semester'],courses if courses is not None else [
            ['UJI101','Uji Pemrograman',3,1],['UJI102','Uji Basis Data',2,2],['UJI103','Uji Jaringan',3,3]])
        sheet('CPL',['kode','pernyataan'],cpls if cpls is not None else [
            ['CPL-01','Menganalisis kebutuhan'],['CPL-02','Merancang solusi']])
        sheet('Bobot',['kode_mk','kode_cpl','bobot','alasan'],weights if weights is not None else [
            ['UJI101','CPL-01',0.10,'alasan a'],['UJI102','CPL-01',0.05,'alasan b'],
            ['UJI102','CPL-02',0.20,'alasan c'],['UJI103','CPL-02',0.15,'alasan d']])
        return wb

    def _post(self,user,url,aksi,wb,**extra):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buffer=io.BytesIO();wb.save(buffer)
        self.client.force_login(user)
        return self.client.post(url,{'aksi':aksi,'berkas':SimpleUploadedFile('berkas.xlsx',buffer.getvalue()),**extra},follow=True)

    def _frame_post(self,aksi,wb,user=None):
        return self._post(user or self.kaprodi,'/kurikulum/impor/',aksi,wb,program='PRG01')

    def _counts(self):
        return [model.objects.count() for model in self.TABLES]

    def _imported(self):
        self._frame_post('impor',self._frame())
        return Curriculum.objects.get(code='KUR-UJI',version=1)

    def _target_wb(self,rows):
        from openpyxl import Workbook
        wb=Workbook();ws=wb.active;ws.title='Target'
        ws.append(['kode_cpl','periode','ambang','target'])
        for row in rows:ws.append(row)
        return wb

    def test_01_access_by_role(self):
        for user,code in ((self.kaprodi,200),(self.gpm,200),(self.teacher,403),(self.student,403)):
            self.client.force_login(user)
            with self.subTest(user=user.username):
                self.assertEqual(self.client.get('/kurikulum/').status_code,code)
                self.assertEqual(self.client.get('/kurikulum/CUR1/').status_code,code)
        self.client.force_login(self.kaprodi)
        page=self.client.get('/kurikulum/CUR1/')
        self.assertContains(page,'impor-target/');self.assertContains(page,'Bobot mata kuliah terhadap CPL')
        self.assertContains(self.client.get('/kurikulum/'),'Impor kerangka kurikulum')
        self.assertContains(self.client.get('/'),'href="/kurikulum/"')
        self.client.force_login(self.gpm)
        self.assertNotContains(self.client.get('/kurikulum/CUR1/'),'impor-target/')
        self.assertNotContains(self.client.get('/kurikulum/'),'Impor kerangka kurikulum')
        self.assertEqual(self.client.get('/kurikulum/template/kerangka/').status_code,403)
        self.client.force_login(self.student)
        self.assertNotContains(self.client.get('/'),'href="/kurikulum/"')

    def test_02_templates_download(self):
        from openpyxl import load_workbook
        self.client.force_login(self.kaprodi)
        wb=load_workbook(io.BytesIO(self.client.get('/kurikulum/template/kerangka/').content))
        self.assertEqual(wb.sheetnames,['Petunjuk','Kurikulum','MataKuliah','CPL','Pemetaan_CPL','Target','Daftar_Periode'])
        self.assertEqual([c.value for c in wb['Pemetaan_CPL'][1]],['kode_mk','kode_cpl','kontribusi','alasan'])
        self.assertEqual([c.value for c in wb['Target'][1]],['kode_cpl','periode','ambang','target'])
        wb=load_workbook(io.BytesIO(self.client.get('/kurikulum/CUR1/template/target/').content))
        self.assertEqual(wb.sheetnames,['Petunjuk','Target'])
        rows=list(wb['Target'].iter_rows(values_only=True))
        self.assertEqual(list(rows[0]),['kode_cpl','periode','ambang','target'])
        self.assertEqual(rows[1],('CPL-01',None,70,75))
        self.assertIn('   2020/2021 GANJIL',[r[0] for r in wb['Petunjuk'].iter_rows(values_only=True)])

    def test_03_periksa_saves_nothing(self):
        before=self._counts();logs=AuditLog.objects.count()
        response=self._frame_post('periksa',self._frame())
        self.assertContains(response,'Periksa lolos. Belum ada yang disimpan')
        self.assertContains(response,'3 mata kuliah (3 baru, 0 dipakai ulang), 2 CPL, 4 bobot')
        self.assertEqual(self._counts(),before);self.assertEqual(AuditLog.objects.count(),logs)

    def test_04_impor_saves_approved_rows_and_audit(self):
        response=self._frame_post('impor',self._frame())
        self.assertContains(response,'Impor berhasil')
        cur=Curriculum.objects.get(code='KUR-UJI',version=1)
        self.assertEqual(response.redirect_chain[-1][0],f'/kurikulum/{cur.pk}/')
        self.assertEqual((cur.status,cur.owner_id,cur.total_points),('Approved','U01',Decimal('144')))
        self.assertIsNotNone(cur.approved_at)
        self.assertEqual(CurriculumCourse.objects.filter(curriculum=cur).count(),3)
        self.assertEqual(set(Cpl.objects.filter(curriculum=cur).values_list('status','owner_id','version')),{('Active','U01',1)})
        maps=CourseCplMap.objects.filter(curriculum_course__curriculum=cur)
        self.assertEqual(set(maps.values_list('status','version')),{('Approved',1)})
        self.assertEqual(maps.get(curriculum_course__course__code='UJI101').contribution,Decimal('0.1'))
        log=AuditLog.objects.get(curriculum=cur,action='ImportKerangkaKurikulum')
        self.assertEqual(log.snapshot.body['after']['jumlah']['bobot'],4)
        self.assertEqual(len(log.snapshot.body['after']['sha256']),64)
        page=self.client.get(f'/kurikulum/{cur.pk}/')
        self.assertContains(page,'UJI103');self.assertContains(page,'Total SKS')

    def test_05_same_code_and_version_is_rejected(self):
        self._imported();before=self._counts()
        response=self._frame_post('impor',self._frame())
        self.assertContains(response,'Impor ditolak. Tidak ada data yang disimpan')
        self.assertContains(response,'sudah dipakai. Perubahan dilakukan dengan versi baru.')
        self.assertEqual(self._counts(),before)
        self._frame_post('impor',self._frame(version=2))
        self.assertTrue(Curriculum.objects.filter(code='KUR-UJI',version=2).exists())

    def test_06_existing_course_reused_only_when_same(self):
        same=self._frame(courses=[['IF001',' pemrograman ',3,1]],weights=[['IF001','CPL-01',0.1,'a'],['IF001','CPL-02',0.1,'b']])
        response=self._frame_post('impor',same)
        self.assertContains(response,'1 mata kuliah (0 baru, 1 dipakai ulang)')
        self.assertEqual(Course.objects.filter(program_id='PRG01',code='IF001').count(),1)
        before=self._counts()
        different=self._frame(version=2,courses=[['IF001','Pemrograman',4,1]],weights=[])
        response=self._frame_post('impor',different)
        self.assertContains(response,'sudah terdaftar sebagai &quot;Pemrograman&quot;, 3 SKS')
        self.assertEqual(self._counts(),before)

    def test_07_bad_weights_report_sheet_and_row(self):
        before=self._counts()
        wb=self._frame(weights=[['UJI101','CPL-01',0,'a'],['UJI999','CPL-01',0.1,'b'],
                                ['UJI101','CPL-99',0.1,'c'],['UJI102','CPL-02',0.1,'d'],['UJI102','CPL-02',0.2,'e']])
        response=self._frame_post('periksa',wb)
        self.assertContains(response,'Sheet Bobot baris 2: bobot harus angka lebih dari 0 dan paling besar 1.')
        self.assertContains(response,'Sheet Bobot baris 3: kode_mk &quot;UJI999&quot; tidak ada di sheet MataKuliah.')
        self.assertContains(response,'Sheet Bobot baris 4: kode_cpl &quot;CPL-99&quot; tidak ada di sheet CPL.')
        self.assertContains(response,'Sheet Bobot baris 6: pasangan UJI102–CPL-02 ganda di berkas.')
        self.assertEqual(self._counts(),before)

    def test_08_cpl_without_weight_is_only_a_warning(self):
        wb=self._frame(cpls=[['CPL-01','a'],['CPL-02','b'],['CPL-03','c']])
        response=self._frame_post('impor',wb)
        self.assertContains(response,'Impor berhasil')
        self.assertContains(response,'Peringatan: CPL-03 belum diukur mata kuliah mana pun.')
        self.assertTrue(Cpl.objects.filter(curriculum__code='KUR-UJI',code='CPL-03').exists())

    def test_09_target_import_saves_outcome_targets(self):
        cur=self._imported();url=f'/kurikulum/{cur.pk}/impor-target/'
        wb=self._target_wb([['CPL-01','2026/2027 ganjil',70,75],['CPL-02','2026/2027 GANJIL',65,80],['CPL-02',None,1,1]])
        response=self._post(self.kaprodi,url,'periksa',wb)
        self.assertContains(response,'Periksa lolos');self.assertFalse(OutcomeTarget.objects.filter(cpl__curriculum=cur).exists())
        response=self._post(self.kaprodi,url,'impor',wb)
        self.assertContains(response,'Tersimpan 2 target CPL untuk periode 2026/2027 GANJIL')
        target=OutcomeTarget.objects.get(cpl__curriculum=cur,cpl__code='CPL-02')
        self.assertEqual((target.period_id,target.formula_id,target.set_by_id,target.threshold,target.target_percent,target.cpmk_id),
                         ('P13','F1','U01',Decimal('65'),Decimal('80'),None))
        self.assertIsNotNone(target.set_at)
        log=AuditLog.objects.get(curriculum=cur,action='ImportTargetCpl')
        self.assertEqual(log.snapshot.body['after']['formula'],['F1'])
        self.assertContains(self.client.get(f'/kurikulum/{cur.pk}/'),'Kaprodi Demo')

    def test_10_bad_or_duplicate_targets_are_rejected(self):
        cur=self._imported();url=f'/kurikulum/{cur.pk}/impor-target/'
        self._post(self.kaprodi,url,'impor',self._target_wb([['CPL-01','2026/2027 GANJIL',70,75]]))
        wb=self._target_wb([['CPL-01','2026/2027 GANJIL',70,75],['CPL-02','2027/2028 GANJIL',70,75],
                            ['CPL-02','2026/2027 GENAP',101,75],['CPL-02','2026/2027 GANJIL',70,75],
                            ['CPL-02','2026/2027 GANJIL',60,75]])
        response=self._post(self.kaprodi,url,'impor',wb)
        self.assertContains(response,'Sheet Target baris 2: CPL-01 pada 2026/2027 GANJIL sudah punya target.')
        self.assertContains(response,'Sheet Target baris 3: periode &quot;2027/2028 GANJIL&quot; tidak dikenal.')
        self.assertContains(response,'Sheet Target baris 4: ambang harus angka 0 sampai 100.')
        self.assertContains(response,'Sheet Target baris 6: CPL-02 pada 2026/2027 GANJIL ganda di berkas.')
        self.assertEqual(OutcomeTarget.objects.filter(cpl__curriculum=cur).count(),1)
        response=self._post(self.kaprodi,url,'impor',self._target_wb([['CPL-01',None,70,75]]))
        self.assertContains(response,'Tidak ada target yang diisi.')

    def test_11_non_kaprodi_cannot_import(self):
        before=self._counts()
        for user in (self.teacher,self.gpm,self.student):
            with self.subTest(user=user.username):
                self.assertEqual(self._frame_post('impor',self._frame(),user=user).status_code,403)
                self.assertEqual(self._post(user,'/kurikulum/CUR1/impor-target/','impor',
                                            self._target_wb([['CPL-01','2026/2027 GANJIL',70,75]])).status_code,403)
        self.assertEqual(self._counts(),before)



class KaprodiEditorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=io.StringIO())
        User = get_user_model()
        cls.kaprodi = User.objects.create_user('editor-kaprodi')
        LoginProfile.objects.create(user=cls.kaprodi, domain_user_id='U01')
        cls.gpm = User.objects.create_user('editor-gpm')
        LoginProfile.objects.create(user=cls.gpm, domain_user_id='U03')
        from .dosen_import import _bytes
        from .kaprodi_import import import_curriculum_workbook
        cls.cur = import_curriculum_workbook(cls.kaprodi, 'PRG01', _bytes(KaprodiFlowTests._frame()), terapkan=True)['curriculum']

    def setUp(self):
        self.client.force_login(self.kaprodi)

    def payload(self):
        # Public form payload from the same dummy workbook used by the importer UAT.
        wb = KaprodiFlowTests._frame()
        data = {'total_points': '150'}
        for sheet in ('MataKuliah', 'CPL', 'Bobot'):
            rows = list(wb[sheet].values)
            data.update({f'{sheet}-TOTAL_FORMS': len(rows)-1, f'{sheet}-INITIAL_FORMS': len(rows)-1})
            for i, row in enumerate(rows[1:]):
                for col, value in zip(rows[0], row):
                    data[f'{sheet}-{i}-{col}'] = str(value)
        data['CPL-0-pernyataan'] = 'Rumusan baru dari editor'
        return data

    def test_revision_preserves_original_and_renders_new_version(self):
        old = list(Cpl.objects.filter(curriculum=self.cur).values('code', 'statement'))
        response = self.client.post(f'/kurikulum/{self.cur.pk}/edit/', self.payload(), follow=True)
        self.assertContains(response, 'KUR-UJI versi 2')
        self.assertContains(response, 'Rumusan baru dari editor')
        self.cur.refresh_from_db()
        self.assertEqual(self.cur.total_points, 144)
        self.assertEqual(list(Cpl.objects.filter(curriculum=self.cur).values('code', 'statement')), old)
        new = Curriculum.objects.get(code='KUR-UJI', version=2)
        self.assertEqual(Course.objects.filter(code__startswith='UJI').count(), 3)
        self.assertEqual(CurriculumCourse.objects.filter(curriculum=new).count(), 3)
        self.assertFalse(OutcomeTarget.objects.filter(cpl__curriculum=new).exists())
        self.assertTrue(AuditLog.objects.filter(curriculum=new, action='ReviseCurriculum').exists())
        self.client.post(f'/kurikulum/{self.cur.pk}/edit/', self.payload())
        self.assertTrue(Curriculum.objects.filter(code='KUR-UJI', version=3).exists())

    def test_invalid_revision_is_atomic_and_keeps_input(self):
        data = self.payload()
        data['Bobot-0-kode_cpl'] = 'CPL-TIDAK-ADA'
        before = (Curriculum.objects.count(), AuditLog.objects.count(), Course.objects.count())
        response = self.client.post(f'/kurikulum/{self.cur.pk}/edit/', data)
        self.assertContains(response, 'Perubahan belum disimpan')
        self.assertContains(response, 'Rumusan baru dari editor')
        self.assertEqual((Curriculum.objects.count(), AuditLog.objects.count(), Course.objects.count()), before)
        data = self.payload()
        data['MataKuliah-0-nama'] = 'Mengubah master bersama'
        self.assertContains(self.client.post(f'/kurikulum/{self.cur.pk}/edit/', data), 'Nama dan SKS harus sama')
        self.assertEqual(Curriculum.objects.filter(code='KUR-UJI').count(), 1)

    def test_form_can_add_and_remove_rows_and_reject_nonfinite_points(self):
        data = self.payload()
        data.update({'MataKuliah-3-kode': 'UJI104', 'MataKuliah-3-nama': 'MK Tambahan', 'MataKuliah-3-sks': '2', 'MataKuliah-3-semester': '4', 'MataKuliah-TOTAL_FORMS': '4', 'Bobot-0-DELETE': 'on'})
        self.client.post(f'/kurikulum/{self.cur.pk}/edit/', data)
        new = Curriculum.objects.get(code='KUR-UJI', version=2)
        self.assertEqual(CurriculumCourse.objects.filter(curriculum=new).count(), 4)
        self.assertEqual(CourseCplMap.objects.filter(curriculum_course__curriculum=new).count(), 3)
        data['total_points'] = 'NaN'
        response = self.client.post(f'/kurikulum/{self.cur.pk}/edit/', data)
        self.assertContains(response, 'Perubahan belum disimpan')
        self.assertFalse(Curriculum.objects.filter(code='KUR-UJI', version=3).exists())

    def test_cohort_link_is_idempotent_and_audited(self):
        url = f'/kurikulum/{self.cur.pk}/angkatan/'
        response = self.client.post(url, {'entry_year': '2027'}, follow=True)
        self.assertContains(response, 'Angkatan 2027 berhasil ditautkan')
        self.assertEqual(Cohort.objects.get(program=self.cur.program, entry_year=2027).curriculum_id, self.cur.pk)
        n = AuditLog.objects.filter(action='LinkCohortCurriculum').count()
        self.assertContains(self.client.post(url, {'entry_year': '2027'}, follow=True), 'sudah tertaut')
        self.assertEqual(AuditLog.objects.filter(action='LinkCohortCurriculum').count(), n)
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_used_cohort_cannot_move_but_empty_cohort_can(self):
        from .kaprodi_edit import link_cohort
        used = Cohort.objects.get(pk='COH1')
        old = used.curriculum_id
        with self.assertRaises(ValidationError):
            link_cohort(self.kaprodi, self.cur.pk, used.entry_year)
        used.refresh_from_db()
        self.assertEqual(used.curriculum_id, old)
        empty = Cohort.objects.create(program=self.cur.program, curriculum_id=old, entry_year=2031, status='Active')
        link_cohort(self.kaprodi, self.cur.pk, 2031)
        empty.refresh_from_db()
        self.assertEqual(empty.curriculum_id, self.cur.pk)

    def test_gpm_and_other_program_cannot_write(self):
        from .kaprodi_edit import link_cohort, save_curriculum_revision
        self.client.force_login(self.gpm)
        for suffix in ('edit/', 'angkatan/'):
            self.assertEqual(self.client.post(f'/kurikulum/{self.cur.pk}/{suffix}', self.payload()).status_code, 403)
        with self.assertRaises(PermissionDenied):
            link_cohort(self.gpm, self.cur.pk, 2032)
        other = Program.objects.create(code='OTHER', name='Program lain')
        other_cur = Curriculum.objects.create(program=other, code='OTHER', version=1, status='Approved', owner_id='U01')
        self.client.force_login(self.kaprodi)
        self.assertEqual(self.client.get(f'/kurikulum/{other_cur.pk}/edit/').status_code, 404)
        with self.assertRaises(PermissionDenied):
            save_curriculum_revision(self.kaprodi, other_cur.pk, 144, {})


@GPM_FLOW
class DosenEditorTests(TestCase):
    """Rencana docs/implementation/2026-12-10-dosen-pengampu.md, skenario T01–T10 (kelas K66)."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.teacher=User.objects.create_user('eddosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('edgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.student=Student.objects.get(nim='2026IF001')

    # ---- helpers
    def _editor_data(self,response,**changes):
        from datetime import datetime
        def fmt(value):
            if value is None:return ''
            if isinstance(value,datetime):return value.strftime('%Y-%m-%dT%H:%M')
            if isinstance(value,Decimal):return format(value.normalize(),'f')
            return str(value)
        form=response.context['form'];data={'judul':fmt(form.initial['judul']),'base':form.initial['base']}
        for group in response.context['groups']:
            fs=group['forms'];rows=[f for f in fs if f.initial]
            data[f'{fs.prefix}-TOTAL_FORMS']=str(len(rows));data[f'{fs.prefix}-INITIAL_FORMS']=str(len(rows))
            data[f'{fs.prefix}-MIN_NUM_FORMS']='0';data[f'{fs.prefix}-MAX_NUM_FORMS']='100'
            for row in rows:
                for name in row.fields:
                    if name!='DELETE':data[row.add_prefix(name)]=fmt(row.initial.get(name))
        data.update(changes)
        return data

    def _open_editor(self,user=None,pk='K66',query=''):
        self.client.force_login(user or self.teacher)
        return self.client.get(f'/classes/{pk}/rps/edit/{query}')

    def _save_editor(self,pk='K66',**changes):
        data=self._editor_data(self._open_editor(pk=pk),**changes)
        return self.client.post(f'/classes/{pk}/rps/edit/',data,follow=True)

    def _press(self,user,aksi,**extra):
        self.client.force_login(user)
        return self.client.post('/classes/K66/aksi/',{'aksi':aksi,**extra},follow=True)

    def _verified_from_editor(self,**changes):
        self._save_editor(**changes)
        self._press(self.teacher,'ajukan_rps');self._press(self.gpm,'verifikasi_rps')
        rps=Rps.objects.filter(class_ref_id='K66').order_by('-version').first()
        self.assertEqual(rps.status,'Verified')
        return rps

    def _score_form(self,enrollment=None):
        self.client.force_login(self.teacher)
        query=f'?peserta={enrollment.pk}' if enrollment else ''
        response=self.client.get(f'/classes/K66/nilai/edit/{query}')
        self.assertEqual(response.status_code,200)
        return response

    def _score_post(self,response,values):
        form=response.context['form'];enrollment=response.context['enrollment']
        data={'base':form.initial['base']}
        for i,a in enumerate(form.assessments):
            if a.code in values:data[f'score_{i}']=str(values[a.code])
        return self.client.post(f'/classes/K66/nilai/edit/?peserta={enrollment.pk}',data,follow=True)

    def _all_scores(self,rps,first=(94,92,90),rest=(50,50,50)):
        from openpyxl import load_workbook
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.teacher)
        wb=legacy_scores(load_workbook(io.BytesIO(self.client.get('/classes/K66/template/nilai/').content)));ws=wb['Nilai']
        for row in range(2,ws.max_row+1):
            vals=first if ws.cell(row=row,column=1).value=='2026IF001' else rest
            for col,v in enumerate(vals,start=3):ws.cell(row=row,column=col,value=v)
        buf=io.BytesIO();wb.save(buf)
        self.client.post('/classes/K66/aksi/',{'aksi':'impor_nilai','berkas':SimpleUploadedFile('n.xlsx',buf.getvalue())})
        self._press(self.teacher,'rilis_nilai');self._press(self.teacher,'hitung')
        self.assertFalse(Score.objects.filter(assessment__rps=rps,status='Draft').exists())

    # ---- T01–T03 editor RPS
    def test_t01_editor_saves_new_draft_version_and_keeps_old(self):
        before=Rps.objects.get(pk='RPS66')
        response=self._open_editor();self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['form'].initial['judul'],before.title)
        response=self._save_editor(**{'CPMK-0-pernyataan':'Menganalisis protokol Jaringan Komputer'})
        self.assertContains(response,'RPS versi 2 tersimpan sebagai Draft')
        v2=Rps.objects.get(class_ref_id='K66',version=2)
        self.assertEqual(v2.status,'Draft')
        cpmk=RpsCpmk.objects.get(rps=v2,cpmk__code='CPMK-1').cpmk
        self.assertEqual((cpmk.statement,cpmk.version),('Menganalisis protokol Jaringan Komputer',2))
        self.assertEqual(Cpmk.objects.get(pk='CP6-1').statement,'Menganalisis prinsip Jaringan Komputer')
        self.assertEqual(Rps.objects.get(pk='RPS66').status,before.status)
        self.assertTrue(AuditLog.objects.filter(rps=v2,action='EditRPS').exists())
        self.assertTrue(OutcomeTarget.objects.filter(cpmk_id='CP6-1').exists())

    def test_t02_invalid_editor_input_is_atomic_and_kept(self):
        counts=(Rps.objects.count(),Cpmk.objects.count(),Assessment.objects.count())
        response=self._save_editor(**{'Asesmen-0-bobot':'0.1'})
        self.assertContains(response,'RPS belum disimpan')
        self.assertContains(response,'Jumlah bobot asesmen harus 1; sekarang 0.9')
        self.assertContains(response,'value="0.1"')
        response=self._save_editor(**{'CPMK_CPL-0-kontribusi':'NaN'})
        self.assertContains(response,'RPS belum disimpan')
        response=self._save_editor(**{'CPMK_CPL-0-kode_cpl':'CPL-99'})
        self.assertContains(response,'RPS belum disimpan')
        response=self._save_editor(**{'Pertemuan-15-minggu':'15'})
        self.assertContains(response,'harus tepat 16 minggu')
        self.assertEqual((Rps.objects.count(),Cpmk.objects.count(),Assessment.objects.count()),counts)

    def test_t03_reuse_is_scoped_and_get_does_not_write(self):
        k66=ClassSection.objects.get(pk='K66')
        twin=ClassSection.objects.create(id='KTWIN',curriculum_course=k66.curriculum_course,cohort=k66.cohort,
            period=k66.period,code='2026-IF006-B',delivery_type='Regular',status='Active')
        TeachingAssignment.objects.create(id='TATWIN',class_ref=twin,user_id='U02',responsibility='Coordinator')
        other=Rps.objects.exclude(class_ref__curriculum_course=k66.curriculum_course).first()
        before=Rps.objects.count()
        response=self._open_editor(pk='KTWIN',query='?source=RPS66')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['source'].pk,'RPS66')
        self.assertEqual(len([f for f in response.context['groups'][1]['forms'] if f.initial]),2)
        self.assertEqual(self._open_editor(pk='KTWIN',query=f'?source={other.pk}').status_code,404)
        self.assertEqual(Rps.objects.count(),before)
        data=self._editor_data(self._open_editor(pk='KTWIN',query='?source=RPS66'))
        self.client.post('/classes/KTWIN/rps/edit/',data)
        self.assertEqual(Rps.objects.get(class_ref_id='KTWIN').version,1)
        self.assertFalse(Score.objects.filter(enrollment__class_ref_id='KTWIN').exists())
        gpm_editor=self._open_editor(user=self.gpm)
        self.assertEqual(gpm_editor.status_code,403)

    # ---- T04–T05 review RPS
    def test_t04_return_then_revise_and_verify(self):
        self._save_editor();self._press(self.teacher,'ajukan_rps')
        v2=Rps.objects.get(class_ref_id='K66',version=2);self.assertEqual(v2.status,'Submitted')
        self.assertEqual(self._open_editor().status_code,302)
        response=self._press(self.gpm,'kembalikan_rps',catatan='Perjelas CPMK-1.',rps_id=v2.pk)
        self.assertContains(response,'dikembalikan kepada dosen')
        v2.refresh_from_db();self.assertEqual((v2.status,v2.submitted_at),('Draft',None))
        self.assertTrue(Approval.objects.filter(rps=v2,to_status='Draft',comment='Perjelas CPMK-1.').exists())
        self.assertTrue(AuditLog.objects.filter(rps=v2,action='ReturnRPS').exists())
        self._save_editor(**{'CPMK-0-pernyataan':'Menganalisis protokol Jaringan Komputer'})
        page=self.client.get('/classes/K66/');self.assertContains(page,'Perjelas CPMK-1.')
        self._press(self.teacher,'ajukan_rps');self._press(self.gpm,'verifikasi_rps')
        self.assertEqual(Rps.objects.get(class_ref_id='K66',version=3).status,'Verified')

    def test_t05_invalid_returns_change_nothing(self):
        self._save_editor();self._press(self.teacher,'ajukan_rps')
        v2=Rps.objects.get(class_ref_id='K66',version=2);audits=AuditLog.objects.count()
        self.assertContains(self._press(self.gpm,'kembalikan_rps',catatan='   ',rps_id=v2.pk),'Catatan perbaikan wajib diisi')
        self.assertContains(self._press(self.teacher,'kembalikan_rps',catatan='x',rps_id=v2.pk),'tidak berwenang')
        self.assertContains(self._press(self.gpm,'kembalikan_rps',catatan='x',rps_id='RPS66'),'Versi RPS berubah')
        v2.refresh_from_db();self.assertEqual(v2.status,'Submitted')
        self.assertEqual(AuditLog.objects.count(),audits)
        self.assertFalse(Approval.objects.filter(rps=v2).exists())
        Rps.objects.filter(pk=v2.pk).update(author_id='U03')
        self.assertContains(self._press(self.gpm,'kembalikan_rps',catatan='x',rps_id=v2.pk),'tidak dapat meninjau RPS sendiri')
        Rps.objects.filter(pk=v2.pk).update(author_id='U02',status='Draft')
        self.assertContains(self._press(self.gpm,'kembalikan_rps',catatan='x',rps_id=v2.pk),'Hanya RPS Submitted')

    # ---- T06–T07 editor nilai
    def test_t06_score_editor_creates_corrects_and_rejects(self):
        rps=self._verified_from_editor()
        enrollment=Enrollment.objects.get(class_ref_id='K66',student=self.student)
        self.assertContains(self._score_post(self._score_form(enrollment),{'A1':80}),'1 baru')
        stale=self._score_form(enrollment)
        self.assertContains(self._score_post(self._score_form(enrollment),{'A1':85}),'1 diperbarui')
        score=Score.objects.get(enrollment=enrollment,assessment__rps=rps,assessment__code='A1')
        self.assertEqual((score.raw_score,score.attempt,score.status),(Decimal(85),1,'Draft'))
        self.assertEqual(RubricScore.objects.get(score=score).points,Decimal(85))
        self.assertContains(self._score_post(stale,{'A1':10}),'berubah sejak form dibuka')
        self.assertContains(self._score_post(self._score_form(enrollment),{'A1':150}),'Nilai belum disimpan')
        self.assertContains(self._score_post(self._score_form(enrollment),{'A1':'NaN'}),'Nilai belum disimpan')
        score.refresh_from_db();self.assertEqual(score.raw_score,Decimal(85))

    def test_t07_released_scores_stay_locked(self):
        rps=self._verified_from_editor()
        enrollment=Enrollment.objects.get(class_ref_id='K66',student=self.student)
        self._score_post(self._score_form(enrollment),{'A1':80,'A2':80,'A3':80})
        old=self._score_form(enrollment)
        self._press(self.teacher,'rilis_nilai')
        self.assertContains(self._score_post(old,{'A1':10}),'berubah sejak form dibuka')
        fresh=self._score_form(enrollment)
        self.assertTrue(all(f.disabled for n,f in fresh.context['form'].fields.items() if n!='base'))
        self.assertContains(fresh,'sudah Released dan terkunci')
        self.assertEqual(Score.objects.filter(enrollment=enrollment,assessment__rps=rps).count(),3)
        self.assertFalse(Score.objects.filter(enrollment=enrollment,attempt__gt=1).exists())
        self.assertFalse(CalculationRun.objects.filter(class_ref_id='K66').exists())

    # ---- T08–T10 hasil dan status
    def test_t08_profile_survives_cpmk_revision_without_new_target(self):
        rps=self._verified_from_editor(**{'CPMK-0-pernyataan':'Menganalisis protokol Jaringan Komputer'})
        targets=OutcomeTarget.objects.count()
        self._all_scores(rps)
        self.assertEqual(OutcomeTarget.objects.count(),targets)
        revised=RpsCpmk.objects.get(rps=rps,cpmk__code='CPMK-1').cpmk
        self.assertFalse(OutcomeTarget.objects.filter(cpmk=revised).exists())
        profile=build_student_cpl_profile(self.student)
        group=next(g for g in profile['groups'] if g['code']=='CPL-01')
        rcs={rc['code']:rc['score'] for course in group['courses'] for rc in course['rcs']}
        self.assertEqual(rcs['CPMK-1'].quantize(Decimal('.01')),Decimal('93.00'))
        self.assertEqual(rcs['CPMK-2'].quantize(Decimal('.01')),Decimal('90.00'))

    def test_t09_profile_reads_frozen_snapshot_not_live_scores(self):
        rps=self._verified_from_editor()
        self._all_scores(rps)
        before=build_student_cpl_profile(self.student)
        Score.objects.filter(enrollment__student=self.student,assessment__rps=rps).update(raw_score=1,rubric_score_total=1)
        after=build_student_cpl_profile(self.student)
        self.assertEqual([g['value'] for g in before['groups']],[g['value'] for g in after['groups']])
        course=next(c for g in after['groups'] if g['code']=='CPL-01' for c in g['courses'])
        self.assertEqual(course['cpl_snapshot'].value,Decimal('92.7'))

    def test_t10_steps_follow_latest_version_while_old_verified_feeds_scores(self):
        v2=self._verified_from_editor()
        self._save_editor()
        page=self.client.get('/classes/K66/')
        steps=dict(page.context['steps'])
        self.assertTrue(steps['RPS disiapkan']);self.assertFalse(steps['RPS diajukan']);self.assertFalse(steps['RPS diverifikasi'])
        self.assertEqual(page.context['official'].pk,v2.pk)
        self.assertContains(page,f'Nilai memakai RPS versi {v2.version} (Verified)')


@GPM_FLOW
class DosenWaliTests(TestCase):
    """K-14 dan K-15 Dosen Wali serta keputusan 'ada CPL di bawah ambang?' (D09)."""
    SCORES={'2026IF001':(94,92,90),'2026IF002':(80,78,85),'2026IF003':(75,71,68),'2026IF004':(88,84,60),
            '2026IF005':(75,70,72),'2026IF006':(90,95,88),'2026IF007':(55,62,58),'2026IF008':(70,74,79),
            '2026IF009':(82,86,91),'2026IF010':(60,64,52)}

    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.teacher=User.objects.create_user('wdosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('wgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.wali=User.objects.create_user('wwali');LoginProfile.objects.create(user=cls.wali,domain_user_id='U04')

    def _run_k66(self):
        from openpyxl import load_workbook
        from django.core.files.uploadedfile import SimpleUploadedFile
        def upload(aksi,wb):
            buf=io.BytesIO();wb.save(buf)
            self.client.post('/classes/K66/aksi/',{'aksi':aksi,'berkas':SimpleUploadedFile('x.xlsx',buf.getvalue())})
        self.client.force_login(self.teacher)
        upload('impor_rps',load_workbook(io.BytesIO(self.client.get('/classes/K66/template/rps/').content)))
        self.client.post('/classes/K66/aksi/',{'aksi':'ajukan_rps'})
        self.client.force_login(self.gpm);self.client.post('/classes/K66/aksi/',{'aksi':'verifikasi_rps'})
        self.client.force_login(self.teacher)
        wb=legacy_scores(load_workbook(io.BytesIO(self.client.get('/classes/K66/template/nilai/').content)));ws=wb['Nilai']
        for row in range(2,ws.max_row+1):
            for col,v in enumerate(self.SCORES[ws.cell(row=row,column=1).value],start=3):ws.cell(row=row,column=col,value=v)
        upload('impor_nilai',wb)
        self.client.post('/classes/K66/aksi/',{'aksi':'rilis_nilai'});self.client.post('/classes/K66/aksi/',{'aksi':'hitung'})
        self.assertTrue(CalculationRun.objects.filter(class_ref_id='K66',status='Completed').exists())
        self.client.force_login(self.wali)

    def test_k14_list_shows_only_active_advisees_and_empty_status_before_calculation(self):
        self.client.force_login(self.wali)
        page=self.client.get('/students/')
        self.assertEqual([s.nim for s in page.context['page']],[f'2026IF{n:03d}' for n in range(1,11)])
        self.assertContains(page,'Belum ada capaian')
        self.assertNotContains(page,'2020IF001')

    def test_k14_status_column_and_attention_filter(self):
        self._run_k66()
        page=self.client.get('/students/')
        status={s.nim:s.attention for s in page.context['page']}
        self.assertEqual(status['2026IF001']['below'],[])
        self.assertEqual(status['2026IF007']['below'],['CPL-01','CPL-02','CPL-03'])
        self.assertContains(page,'Perlu perhatian: CPL-01, CPL-02, CPL-03')
        flagged=self.client.get('/students/?perhatian=1')
        nims=[s.nim for s in flagged.context['page']]
        self.assertIn('2026IF007',nims);self.assertIn('2026IF010',nims);self.assertNotIn('2026IF001',nims)
        self.assertTrue(all(s.attention['below'] for s in flagged.context['page']))

    def test_k15_detail_marks_cpl_below_threshold(self):
        self._run_k66()
        low=self.client.get('/students/2026IF007/cpl/')
        self.assertEqual(low.status_code,200)
        self.assertEqual([g['threshold'] for g in low.context['profile']['groups']],[Decimal(70)]*3)
        self.assertContains(low,'Perlu perhatian:');self.assertContains(low,'Di bawah ambang 70')
        high=self.client.get('/students/2026IF001/cpl/')
        self.assertContains(high,'Semua CPL yang sudah terukur mencapai ambang')
        self.assertEqual(high.context['profile']['below_groups'],[])

    def test_wali_boundaries(self):
        self._run_k66()
        self.assertEqual(self.client.get('/students/2020IF001/cpl/').status_code,404)
        self.assertEqual(self.client.get('/cqi/').status_code,403)
        # K15 (bimbingan 10 Des 2026): wali tidak membuka halaman kelas/RPS sama sekali.
        self.assertEqual(self.client.get('/classes/K66/template/nilai/').status_code,404)
        self.assertEqual(self.client.get('/classes/K66/').status_code,404)
        self.assertNotContains(self.client.get('/classes/'),'classlink')
        self.assertEqual(self.client.post('/classes/K66/aksi/',{'aksi':'hitung'}).status_code,404)
        # Capaian mahasiswa bimbingan tetap terbaca (UC4).
        self.assertEqual(self.client.get('/students/2026IF001/cpl/').status_code,200)

    def test_imported_profile_uses_dataset_threshold_and_unknown_is_not_flagged(self):
        from types import SimpleNamespace
        from obe.services import annotate_cpl_thresholds
        profile=annotate_cpl_thresholds({'imported':True,'dataset':SimpleNamespace(threshold=Decimal(60)),
            'groups':[{'code':'CPL-A','value':Decimal('55')},{'code':'CPL-B','value':Decimal('80')}]})
        self.assertEqual([g['code'] for g in profile['below_groups']],['CPL-A'])
        unknown=annotate_cpl_thresholds({'groups':[{'id':'NOPE','code':'CPL-X','value':Decimal('10'),'courses':[]}]})
        self.assertEqual(unknown['below_groups'],[]);self.assertFalse(unknown['threshold_known'])


@GPM_FLOW
class MahasiswaNilaiSayaTests(TestCase):
    """A53: mahasiswa melihat nilai asesmennya sendiri yang sudah Released, tidak milik teman."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.teacher=User.objects.create_user('mdosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('mgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.me=User.objects.create_user('mmhs')
        LoginProfile.objects.create(user=cls.me,domain_user_id=Student.objects.get(nim='2026IF001').user_id)

    def _upload(self,aksi,wb):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf=io.BytesIO();wb.save(buf)
        return self.client.post('/classes/K66/aksi/',{'aksi':aksi,'berkas':SimpleUploadedFile('x.xlsx',buf.getvalue())})

    def _scores_as_draft(self):
        from openpyxl import load_workbook
        self.client.force_login(self.teacher)
        self._upload('impor_rps',load_workbook(io.BytesIO(self.client.get('/classes/K66/template/rps/').content)))
        self.client.post('/classes/K66/aksi/',{'aksi':'ajukan_rps'})
        self.client.force_login(self.gpm);self.client.post('/classes/K66/aksi/',{'aksi':'verifikasi_rps'})
        self.client.force_login(self.teacher)
        wb=legacy_scores(load_workbook(io.BytesIO(self.client.get('/classes/K66/template/nilai/').content)));ws=wb['Nilai']
        for row in range(2,ws.max_row+1):
            mine=ws.cell(row=row,column=1).value=='2026IF001'
            for col,v in zip((3,4,5),(94,92,90) if mine else (11,22,33)):ws.cell(row=row,column=col,value=v)
        self._upload('impor_nilai',wb)

    def test_no_section_before_rps_verified(self):
        self.client.force_login(self.me)
        page=self.client.get('/classes/K66/')
        self.assertEqual(page.status_code,200);self.assertNotContains(page,'Nilai saya')

    def test_draft_hidden_then_released_own_scores_only(self):
        self._scores_as_draft()
        self.client.force_login(self.me)
        page=self.client.get('/classes/K66/')
        self.assertContains(page,'Nilai saya');self.assertContains(page,'Belum dirilis')
        self.assertTrue(all(row['score'] is None for row in page.context['my_scores']))
        self.assertNotContains(page,'94 / 100')
        self.client.force_login(self.teacher);self.client.post('/classes/K66/aksi/',{'aksi':'rilis_nilai'})
        self.client.force_login(self.me)
        page=self.client.get('/classes/K66/')
        self.assertEqual([(r['assessment'].code,r['score'].raw_score) for r in page.context['my_scores']],
            [('A1',Decimal(94)),('A2',Decimal(92)),('A3',Decimal(90))])
        self.assertContains(page,'94 / 100')
        for other in ('11 / 100','22 / 100','33 / 100','Nilai mahasiswa','2026IF002'):self.assertNotContains(page,other)

    def test_staff_do_not_get_personal_section(self):
        self._scores_as_draft()
        self.client.force_login(self.teacher)
        page=self.client.get('/classes/K66/')
        self.assertNotIn('my_scores',page.context);self.assertContains(page,'Nilai mahasiswa')


@GPM_FLOW
class DataDasarTests(TestCase):
    """BPMN T06 di dalam aplikasi: dari kerangka Kaprodi sampai wali, tanpa Django Admin."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('ddkap');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('dddosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('ddgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.wali=User.objects.create_user('ddwali');LoginProfile.objects.create(user=cls.wali,domain_user_id='U04')

    def _file(self,wb):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf=io.BytesIO();wb.save(buf);return SimpleUploadedFile('x.xlsx',buf.getvalue())

    def _kaprodi_setup(self):
        from pathlib import Path
        from django.core.files.uploadedfile import SimpleUploadedFile
        uat=Path(__file__).resolve().parent.parent/'uat'/'arsip-excel-lama'
        self.client.force_login(self.kaprodi)
        self.client.post('/kurikulum/impor/',{'aksi':'impor','program':'PRG01',
            'berkas':SimpleUploadedFile('k.xlsx',(uat/'kerangka-uat.xlsx').read_bytes())})
        cur=Curriculum.objects.get(code='KUR-UAT',version=1)
        self.client.post(f'/kurikulum/{cur.pk}/impor-target/',{'aksi':'impor',
            'berkas':SimpleUploadedFile('t.xlsx',(uat/'target-uat.xlsx').read_bytes())})
        self.client.post(f'/kurikulum/{cur.pk}/angkatan/',{'entry_year':2028})
        self.assertTrue(Cohort.objects.filter(curriculum=cur,entry_year=2028).exists())
        return cur

    def _basic_wb(self,cur,**override):
        from openpyxl import load_workbook
        wb=load_workbook(io.BytesIO(self.client.get(f'/kurikulum/{cur.pk}/template/data-dasar/').content))
        rows={'Mahasiswa':[[f'2028IF00{i}',f'Mahasiswa UAT {i}',f'mhs2028{i}@example.invalid',2028] for i in (1,2,3)],
              'Kelas':[['2028-UAT201-A','UAT201','2026/2027 GANJIL',2028]],
              'Pengampu':[['2028-UAT201-A','u2@example.invalid']],
              'Peserta':[['2028-UAT201-A',f'2028IF00{i}'] for i in (1,2,3)],
              'Perwalian':[[f'2028IF00{i}','u4@example.invalid','2026-08-01',None] for i in (1,2,3)]}
        rows.update(override)
        for sheet,data in rows.items():
            for r in data:wb[sheet].append(r)
        return wb

    def test_template_lists_references_and_is_kaprodi_only(self):
        cur=self._kaprodi_setup()
        from openpyxl import load_workbook
        wb=load_workbook(io.BytesIO(self.client.get(f'/kurikulum/{cur.pk}/template/data-dasar/').content))
        self.assertEqual(wb.sheetnames[:6],['Petunjuk','Mahasiswa','Kelas','Pengampu','Peserta','Perwalian'])
        self.assertIn(['UAT201','Uji Analisis Sistem',3],[list(r) for r in wb['Daftar_MK'].iter_rows(min_row=2,values_only=True)])
        emails=[r[0] for r in wb['Daftar_Dosen'].iter_rows(min_row=2,values_only=True)]
        self.assertIn('u2@example.invalid',emails);self.assertIn('u4@example.invalid',emails)
        self.client.force_login(self.teacher)
        self.assertIn(self.client.get(f'/kurikulum/{cur.pk}/template/data-dasar/').status_code,(403,404))

    def test_periksa_saves_nothing_and_errors_are_atomic(self):
        cur=self._kaprodi_setup()
        before=(Student.objects.count(),ClassSection.objects.count(),Enrollment.objects.count(),StudentAdvisor.objects.count())
        response=self.client.post(f'/kurikulum/{cur.pk}/impor-data-dasar/',{'aksi':'periksa','berkas':self._file(self._basic_wb(cur))},follow=True)
        self.assertContains(response,'Periksa lolos');self.assertContains(response,'mahasiswa 3 baru')
        bad=self._basic_wb(cur,Kelas=[['2028-UAT201-A','XX999','2099 GANJIL',2030]],
            Pengampu=[['2028-UAT201-A','u4@example.invalid']],Peserta=[['2028-UAT201-A','9999X']])
        response=self.client.post(f'/kurikulum/{cur.pk}/impor-data-dasar/',{'aksi':'impor','berkas':self._file(bad)},follow=True)
        for text in ('Impor ditolak','XX999','2099 GANJIL','belum tertaut','bukan akun Dosen Pengampu','9999X'):
            self.assertContains(response,text)
        self.assertEqual((Student.objects.count(),ClassSection.objects.count(),Enrollment.objects.count(),StudentAdvisor.objects.count()),before)

    def test_reimport_is_idempotent_and_overlap_rejected(self):
        cur=self._kaprodi_setup()
        self.client.post(f'/kurikulum/{cur.pk}/impor-data-dasar/',{'aksi':'impor','berkas':self._file(self._basic_wb(cur))})
        counts=(Student.objects.count(),ClassSection.objects.count(),Enrollment.objects.count(),StudentAdvisor.objects.count())
        response=self.client.post(f'/kurikulum/{cur.pk}/impor-data-dasar/',{'aksi':'impor','berkas':self._file(self._basic_wb(cur))},follow=True)
        self.assertContains(response,'mahasiswa 0 baru (3 sudah ada)')
        self.assertEqual((Student.objects.count(),ClassSection.objects.count(),Enrollment.objects.count(),StudentAdvisor.objects.count()),counts)
        overlap=self._basic_wb(cur,Mahasiswa=[],Kelas=[],Pengampu=[],Peserta=[],
            Perwalian=[['2028IF001','u4@example.invalid','2027-01-01',None]])
        response=self.client.post(f'/kurikulum/{cur.pk}/impor-data-dasar/',{'aksi':'impor','berkas':self._file(overlap)},follow=True)
        self.assertContains(response,'bertumpuk')

    def test_full_chain_in_app_without_admin(self):
        from openpyxl import load_workbook
        cur=self._kaprodi_setup()
        response=self.client.post(f'/kurikulum/{cur.pk}/impor-data-dasar/',{'aksi':'impor','berkas':self._file(self._basic_wb(cur))},follow=True)
        self.assertContains(response,'Impor berhasil')
        cl=ClassSection.objects.get(code='2028-UAT201-A')
        self.assertContains(self.client.get(f'/kurikulum/{cur.pk}/'),'2028-UAT201-A')
        # Dosen: kelas baru muncul dengan tombolnya; susun RPS dari template.
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get('/classes/'),'2028-UAT201-A')
        wb=legacy_rps(load_workbook(io.BytesIO(self.client.get(f'/classes/{cl.pk}/template/rps/').content)))
        self.assertEqual([r[0] for r in wb['Daftar_CPL'].iter_rows(min_row=2,values_only=True)],['CPL-01','CPL-02'])
        for w in range(1,17):
            wb['Pertemuan'].cell(row=w+1,column=2,value=f'Materi {w}');wb['Pertemuan'].cell(row=w+1,column=3,value='Ceramah');wb['Pertemuan'].cell(row=w+1,column=4,value=100)
        wb['CPMK'].append(['CPMK-1','Menganalisis kebutuhan sistem','Cognitive',4])
        wb['CPMK_CPL'].append(['CPMK-1','CPL-01',1,'Analisis']);wb['CPMK_CPL'].append(['CPMK-1','CPL-02',1,'Rancangan'])
        wb['Asesmen'].append(['A1','UAS Analisis','Test',1,100,None])
        wb['Asesmen_CPMK'].append(['A1','CPMK-1',1])
        response=self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'impor_rps','berkas':self._file(wb)},follow=True)
        self.assertContains(response,'RPS versi 1 tersimpan')
        self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'ajukan_rps'})
        self.client.force_login(self.gpm);self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'verifikasi_rps'})
        self.client.force_login(self.teacher)
        wb=legacy_scores(load_workbook(io.BytesIO(self.client.get(f'/classes/{cl.pk}/template/nilai/').content)))
        self.assertEqual([r[0] for r in wb['Nilai'].iter_rows(min_row=2,values_only=True)],['2028IF001','2028IF002','2028IF003'])
        for row,score in zip(range(2,5),(90,80,50)):wb['Nilai'].cell(row=row,column=3,value=score)
        self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'impor_nilai','berkas':self._file(wb)})
        self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'rilis_nilai'})
        response=self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'hitung'},follow=True)
        self.assertContains(response,'Capaian kelas dihitung')
        result=Achievement.objects.get(run__class_ref=cl,scope='Class',target_ref__cpl__code='CPL-01')
        self.assertEqual((result.attained_count,result.valid_count),(2,3))  # ambang 70 dari target-uat
        # Wali: perwalian dari berkas yang sama muncul, dan 2028IF003 ditandai.
        self.client.force_login(self.wali)
        nims=[s.nim for s in self.client.get('/students/?q=2028').context['page']]
        self.assertEqual(nims,['2028IF001','2028IF002','2028IF003'])
        flagged=[s.nim for s in self.client.get('/students/?q=2028&perhatian=1').context['page']]
        self.assertEqual(flagged,['2028IF003'])


@GPM_FLOW
class ImporNilaiLuarTests(TestCase):
    """K-12: unggah nilai dari ekspor SIAP dan dari sheet mata kuliah workbook asesmen (kelas K66, IF006)."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.teacher=User.objects.create_user('sdosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('sgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.nims=list(Enrollment.objects.filter(class_ref_id='K66').order_by('student__nim').values_list('student__nim',flat=True))

    def _post(self,aksi,wb):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf=io.BytesIO();wb.save(buf)
        return self.client.post('/classes/K66/aksi/',{'aksi':aksi,'berkas':SimpleUploadedFile('x.xlsx',buf.getvalue())},follow=True)

    def _verified(self,assessments,parts):
        from openpyxl import load_workbook
        self.client.force_login(self.teacher)
        wb=legacy_rps(load_workbook(io.BytesIO(self.client.get('/classes/K66/template/rps/').content)))
        for sheet,rows in (('Asesmen',assessments),('Asesmen_CPMK',parts)):
            ws=wb[sheet];ws.delete_rows(2,ws.max_row)
            for r in rows:ws.append(r)
        self.assertContains(self._post('impor_rps',wb),'tersimpan sebagai Draft')
        self.client.post('/classes/K66/aksi/',{'aksi':'ajukan_rps'})
        self.client.force_login(self.gpm);self.client.post('/classes/K66/aksi/',{'aksi':'verifikasi_rps'})
        self.client.force_login(self.teacher)
        return Rps.objects.get(class_ref_id='K66',status='Verified')

    def _three(self):
        return self._verified([['A1','Tugas','Tugas',0.2,100,None],['A2','UTS','UTS',0.2,100,None],['A3','UAS','UAS',0.6,100,None]],
                              [['A1','CPMK-1',1],['A2','CPMK-1',1],['A3','CPMK-2',1]])

    def _siap(self,code='IF006',extra_nim='2099IF999'):
        from openpyxl import Workbook
        wb=Workbook();ws=wb.active;ws.title='Sheet1'
        ws.append(['Mata Kuliah',f': {code} - Jaringan Komputer']);ws.append(['Tahun Ajaran',': 2026']);ws.append(['Semester',': Genap']);ws.append([])
        ws.append(['No','NIM','Nama','Nilai Aktivitas Partisipatif','Nilai Hasil Proyek','Nilai Tugas','Nilai Quiz','Nilai UTS','Nilai UAS','Nilai Akhir Angka','Nilai Akhir Huruf'])
        for i,nim in enumerate(self.nims+[extra_nim],start=1):
            ws.append([i,nim,f'Mhs {i}',80,85,70+i,60,75,90 if i==1 else 65,80.5,'A'])
        return wb

    def test_siap_components_map_to_assessments_and_outsiders_are_skipped(self):
        rps=self._three()
        response=self._post('impor_nilai',self._siap())
        self.assertContains(response,'30 baru')
        self.assertContains(response,'Format dikenali: ekspor SIAP')
        self.assertContains(response,'1 NIM bukan peserta kelas ini dilewati')
        first=Enrollment.objects.get(class_ref_id='K66',student__nim=self.nims[0])
        got={s.assessment.code:s.raw_score for s in Score.objects.filter(enrollment=first,assessment__rps=rps)}
        self.assertEqual(got,{'A1':Decimal(71),'A2':Decimal(75),'A3':Decimal(90)})
        self.assertTrue(all(s.status=='Draft' for s in Score.objects.filter(assessment__rps=rps)))
        self.assertEqual(RubricScore.objects.filter(score__assessment__rps=rps).first().feedback,'Diimpor dari ekspor SIAP')

    def test_siap_for_other_course_is_rejected(self):
        rps=self._three()
        response=self._post('impor_nilai',self._siap(code='MKK231'))
        self.assertContains(response,'Berkas untuk mata kuliah MKK231, sedangkan kelas ini IF006')
        self.assertFalse(Score.objects.filter(assessment__rps=rps).exists())

    def test_workbook_course_sheet_final_score_picks_right_sheet(self):
        from openpyxl import Workbook
        rps=self._verified([['NA','Nilai Akhir','Akhir',1,100,None]],[['NA','CPMK-1',0.5],['NA','CPMK-2',0.5]])
        wb=Workbook();summary=wb.active;summary.title='Mhs-Smt1'
        summary.append(['','SEMESTER 1','','CPL:','','CPL-01']);summary.append(['','','','MK:','','IF006'])
        summary.append(['NO','NIM','NAMA','SMT','POIN'])
        for nim in self.nims:summary.append([1,nim,'x',1,10])
        def course(title,code,score):
            ws=wb.create_sheet(title)
            ws.append([len(self.nims),'',code,'NAMA MK','Skor CPL:','','Peserta :','Kelulusan CPL: ','Bobot CPL-07 :'])
            ws.append([22,'','','',0.7,'',10,1,3])
            ws.append(['Ang','Kelas','NIM','Nama Mahasiswa','Semester','Status','Nilai Akhir Angka ','Nilai Akhir Huruf ','Nilai Bobot (0-4)','PoinBiner','PoinFuzzy','Keputusan'])
            for nim in self.nims+['24060122000000']:ws.append([26,'A',nim,'x',2,'BARU',score,'B',3,2,1.5,'LULUS'])
        course('PBO23','PBO',11);course('IF00623','IF006',77.25)
        response=self._post('impor_nilai',wb)
        self.assertContains(response,'10 baru')
        self.assertContains(response,'Format dikenali: sheet nilai mata kuliah (sheet IF00623)')
        self.assertContains(response,'Nilai Akhir Angka&quot; → NA')
        self.assertEqual(set(Score.objects.filter(assessment__rps=rps).values_list('raw_score',flat=True)),{Decimal('77.25')})

    def test_ambiguous_or_unmatched_columns_are_rejected(self):
        rps=self._verified([['A1','UTS Teori','Ujian',0.5,100,None],['A2','UTS Praktik','Ujian',0.5,100,None]],
                           [['A1','CPMK-1',1],['A2','CPMK-2',1]])
        response=self._post('impor_nilai',self._siap())
        self.assertContains(response,'cocok dengan lebih dari satu asesmen')
        self.assertFalse(Score.objects.filter(assessment__rps=rps).exists())


@GPM_FLOW
class KonversiWorkbookTests(TestCase):
    """Workbook asesmen prodi → template Kerangka + Data dasar → alur resmi sampai wali (angkatan uji 2029)."""
    @classmethod
    def setUpTestData(cls):
        from datetime import date
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('kvkap');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('kvdosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('kvgpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')
        cls.wali=User.objects.create_user('kvwali');LoginProfile.objects.create(user=cls.wali,domain_user_id='U04')
        Period.objects.create(id='P2029A',code='2029/2030 GANJIL',starts_on=date(2029,8,1),ends_on=date(2030,1,31))
        Period.objects.create(id='P2029B',code='2029/2030 GENAP',starts_on=date(2030,2,1),ends_on=date(2030,7,31))

    def _parsed(self):
        from obe.importers import CourseSheet, ParsedWorkbook, ResultRow, StudentRow
        students=[StudentRow(f'2406012990{i}',f'MAHASISWA {i}') for i in (1,2,3)]
        alg=CourseSheet('ALG29','ALGX','ALGORITMA DASAR',1,(('CPL-01',Decimal(3)),),
            tuple(ResultRow(s.nim,s.name,'A' if i<2 else 'B',Decimal(v),4+i) for i,(s,v) in enumerate(zip(students,(80,72,55)))))
        bdx=CourseSheet('BDX30','BDX','BASIS DATA',2,(('CPL-01',Decimal(2)),('CPL-02',Decimal(1))),
            tuple(ResultRow(s.nim,s.name,'A',Decimal(70),4) for s in students))
        return ParsedWorkbook(path=None,sha256='x',cohort_year=2029,students=tuple(students),courses=(alg,bdx),
                              expected_weights={},warnings=())

    def _convert(self):
        from unittest import mock
        from openpyxl import load_workbook
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.kaprodi)
        with mock.patch('obe.kaprodi_views.parse_upload',return_value=self._parsed()):
            response=self.client.post('/kurikulum/konversi-workbook/',{'program':'PRG01','berkas':SimpleUploadedFile('w.xlsx',b'x')})
        self.assertEqual(response.status_code,200)
        self.assertIn('angkatan-2029.xlsx',response['Content-Disposition'])
        return load_workbook(io.BytesIO(response.content))

    def _upload(self,url,aksi,wb,**extra):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf=io.BytesIO();wb.save(buf)
        return self.client.post(url,{'aksi':aksi,'berkas':SimpleUploadedFile('x.xlsx',buf.getvalue()),**extra},follow=True)

    def test_conversion_content_and_missing_parts_block_import(self):
        wb=self._convert()
        self.assertEqual([r for r in wb['MataKuliah'].iter_rows(min_row=2,values_only=True)],[('ALGX','Algoritma Dasar',3,1),('BDX','Basis Data',2,2)])
        self.assertEqual([r for r in wb['CPL'].iter_rows(min_row=2,values_only=True)],[('CPL-01',None),('CPL-02',None)])
        self.assertEqual(sorted(r[0] for r in wb['Kelas'].iter_rows(min_row=2,values_only=True)),['ALG29-A','ALG29-B','BDX30-A'])
        self.assertEqual(wb['Peserta'].max_row-1,6)
        self.assertEqual(wb['Mahasiswa'].max_row-1,3)
        response=self._upload('/kurikulum/impor/','periksa',wb,program='PRG01')
        self.assertContains(response,'pernyataan wajib diisi')
        self.assertFalse(Curriculum.objects.filter(code='KUR-WB2029').exists())

    def test_not_a_workbook_and_non_kaprodi(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.kaprodi)
        buf=io.BytesIO();__import__('openpyxl').Workbook().save(buf)
        response=self.client.post('/kurikulum/konversi-workbook/',{'program':'PRG01','berkas':SimpleUploadedFile('w.xlsx',buf.getvalue())},follow=True)
        self.assertContains(response,'Konversi gagal')
        self.client.force_login(self.teacher)
        response=self.client.post('/kurikulum/konversi-workbook/',{'program':'PRG01','berkas':SimpleUploadedFile('w.xlsx',buf.getvalue())})
        self.assertEqual(response.status_code,403)

    def test_full_chain_from_workbook_to_wali(self):
        from openpyxl import Workbook, load_workbook
        wb=self._convert()
        wb['CPL']['B2']='Mampu merancang algoritma';wb['CPL']['B3']='Mampu mengelola data'
        for kelas in ('ALG29-A','ALG29-B','BDX30-A'):wb['Pengampu'].append([kelas,'u2@example.invalid'])
        for i in (1,2,3):wb['Perwalian'].append([f'2406012990{i}','u4@example.invalid','2026-08-01',None])
        self.assertContains(self._upload('/kurikulum/impor/','impor',wb,program='PRG01'),'KUR-WB2029 versi 1')
        cur=Curriculum.objects.get(code='KUR-WB2029')
        self.client.post(f'/kurikulum/{cur.pk}/angkatan/',{'entry_year':2029})
        response=self._upload(f'/kurikulum/{cur.pk}/impor-data-dasar/','impor',wb)
        self.assertContains(response,'mahasiswa 3 baru; kelas 3 baru; penugasan pengampu 3 baru; peserta kelas 6 baru; perwalian 3 baru')
        from obe.services import calculate_class  # noqa: F401  (alur lewat tombol di bawah)
        cl=ClassSection.objects.get(code='ALG29-A')
        OutcomeTarget.objects.create(period=cl.period,cpl=Cpl.objects.get(curriculum=cur,code='CPL-01'),
            formula=FormulaPolicy.objects.filter(program_id='PRG01').first(),threshold=Decimal(70),target_percent=Decimal(75),
            set_by_id='U01',set_at=timezone.now()-timezone.timedelta(days=1))
        # Dosen: RPS satu asesmen "Nilai Akhir", lalu unggah sheet MK workbook apa adanya.
        self.client.force_login(self.teacher)
        rps=legacy_rps(load_workbook(io.BytesIO(self.client.get(f'/classes/{cl.pk}/template/rps/').content)))
        for w in range(1,17):
            for col,v in ((2,f'Materi {w}'),(3,'Ceramah'),(4,100)):rps['Pertemuan'].cell(row=w+1,column=col,value=v)
        rps['CPMK'].append(['CPMK-1','Merancang algoritma','Cognitive',4])
        rps['CPMK_CPL'].append(['CPMK-1','CPL-01',1,'-'])
        rps['Asesmen'].append(['NA','Nilai Akhir','Akhir',1,100,None]);rps['Asesmen_CPMK'].append(['NA','CPMK-1',1])
        self.assertContains(self._upload(f'/classes/{cl.pk}/aksi/','impor_rps',rps),'RPS versi 1 tersimpan')
        self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'ajukan_rps'})
        self.client.force_login(self.gpm);self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'verifikasi_rps'})
        self.client.force_login(self.teacher)
        source=Workbook();ws=source.active;ws.title='ALG29'
        ws.append([3,'','ALGX','ALGORITMA DASAR','Skor CPL:','','Peserta :','','Bobot CPL-01 :']);ws.append([29,'','','',0.7,'',3,1,3])
        ws.append(['Ang','Kelas','NIM','Nama Mahasiswa','Semester','Status','Nilai Akhir Angka (0,00-100,00)','Nilai Akhir Huruf (A/B/C/D/E)'])
        for nim,kelas,score in (('24060129901','A',80),('24060129902','A',72),('24060129903','B',55)):ws.append([29,kelas,nim,'x',1,'BARU',score,'B'])
        response=self._upload(f'/classes/{cl.pk}/aksi/','impor_nilai',source)
        self.assertContains(response,'2 baru');self.assertContains(response,'1 NIM bukan peserta kelas ini dilewati')
        self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'rilis_nilai'})
        self.assertContains(self.client.post(f'/classes/{cl.pk}/aksi/',{'aksi':'hitung'},follow=True),'Capaian kelas dihitung')
        result=Achievement.objects.get(run__class_ref=cl,scope='Class',target_ref__cpl__code='CPL-01')
        self.assertEqual((result.attained_count,result.valid_count),(2,2))
        self.client.force_login(self.wali)
        self.assertEqual([s.nim for s in self.client.get('/students/?q=24060129').context['page']],
                         ['24060129901','24060129902','24060129903'])


class EditTargetTests(TestCase):
    """Kaprodi mengubah ambang dan target CPL lewat form; nilai lama tercatat, snapshot lama utuh."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('etkap');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('etdosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')

    def test_edit_records_audit_and_keeps_snapshots(self):
        t=OutcomeTarget.objects.get(pk='TP1CPL1');before=Achievement.objects.filter(target_ref=t).values_list('id','target').first()
        self.client.force_login(self.kaprodi)
        page=self.client.get('/kurikulum/CUR1/target/edit/');self.assertEqual(page.status_code,200)
        data={'alasan':'Keputusan rapat prodi'}
        for x in page.context['targets']:data[f'ambang_{x.pk}']=str(x.threshold);data[f'target_{x.pk}']=str(x.target_percent)
        data['ambang_TP1CPL1']='65';data['target_TP1CPL1']='80'
        response=self.client.post('/kurikulum/CUR1/target/edit/',data,follow=True)
        self.assertContains(response,'1 target CPL diperbarui')
        t.refresh_from_db();self.assertEqual((t.threshold,t.target_percent,t.set_by_id),(Decimal(65),Decimal(80),'U01'))
        log=AuditLog.objects.filter(action='EditTargetCPL',curriculum_id='CUR1').latest('timestamp')
        self.assertEqual(log.snapshot.body['before']['target'][0]['ambang'],'70.00000000')
        self.assertEqual(Achievement.objects.filter(target_ref=t).values_list('id','target').first(),before)

    def test_rejects_empty_reason_bad_values_and_non_kaprodi(self):
        self.client.force_login(self.kaprodi)
        base={'ambang_TP1CPL1':'65','target_TP1CPL1':'80'}
        self.assertContains(self.client.post('/kurikulum/CUR1/target/edit/',base),'Alasan perubahan wajib diisi')
        self.assertContains(self.client.post('/kurikulum/CUR1/target/edit/',{**base,'ambang_TP1CPL1':'150','alasan':'x'}),'harus 0–100')
        self.assertEqual(OutcomeTarget.objects.get(pk='TP1CPL1').threshold,Decimal(70))
        self.client.force_login(self.teacher)
        self.assertIn(self.client.get('/kurikulum/CUR1/target/edit/').status_code,(403,404))


class KontrakEnamUseCaseTests(TestCase):
    """Bimbingan 10 Des 2026: beranda Kaprodi, nama menu, Perkuliahan, hitung hanya dosen."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('k6-kaprodi');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('k6-dosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.wali=User.objects.create_user('k6-wali');LoginProfile.objects.create(user=cls.wali,domain_user_id='U04')
        cls.student=User.objects.create_user('k6-mhs');LoginProfile.objects.create(user=cls.student,domain_user_id='US001')

    def test_kaprodi_beranda_berisi_tombol_fitur(self):
        self.client.force_login(self.kaprodi)
        home=self.client.get('/')
        self.assertTemplateUsed(home,'obe/home_kaprodi.html')
        for href in ('/kurikulum/','/radar/','/students/','/matriks/','/classes/'):
            self.assertContains(home,f'href="{href}"')
        self.assertContains(self.client.get('/radar/'),'<h1>Radar CPL</h1>')

    def test_menu_per_aktor(self):
        self.client.force_login(self.wali)
        page=self.client.get('/')
        self.assertContains(page,'Radar CPL');self.assertContains(page,'Radar Mahasiswa');self.assertContains(page,'Matriks CPL')
        self.assertNotContains(page,'href="/classes/"');self.assertNotContains(page,'Tindak Lanjut CQI')
        self.client.force_login(self.student)
        page=self.client.get('/')
        self.assertContains(page,'href="/students/2020IF001/cpl/"')
        self.assertNotContains(page,'href="/radar/"');self.assertNotContains(page,'href="/matriks/"')

    def test_perkuliahan_disaring_tahun_dan_semester(self):
        self.client.force_login(self.kaprodi)
        response=self.client.get('/classes/?tahun=2020/2021&semester=GANJIL')
        self.assertEqual((response.context['year'],response.context['semester']),('2020/2021','GANJIL'))
        codes={c.period.code for _,items in response.context['groups'] for c in items}
        self.assertEqual(codes,{'2020/2021 GANJIL'})
        semua=self.client.get('/classes/?tahun=&semester=')
        self.assertGreater(semua.context['total'],response.context['total'])

    def test_hitung_capaian_hanya_dosen_pengampu(self):
        self.client.force_login(self.kaprodi)
        self.assertNotContains(self.client.get('/classes/K1/'),'Hitung capaian')
        response=self.client.post('/classes/K1/aksi/',{'aksi':'hitung'},follow=True)
        self.assertContains(response,'tidak berwenang')

    def test_cqi_disembunyikan_tanpa_dihapus(self):
        from django.test import override_settings
        self.client.force_login(self.kaprodi)
        self.assertEqual(self.client.get('/cqi/').status_code,404)
        self.assertNotContains(self.client.get('/radar/'),'Tindak Lanjut CQI')
        with override_settings(OBE_SHOW_CQI=True):
            self.assertEqual(self.client.get('/cqi/').status_code,200)
            self.assertContains(self.client.get('/radar/'),'Tindak Lanjut CQI')


@GPM_FLOW
class PetunjukExcelTests(TestCase):
    """Sheet Petunjuk tidak boleh punya baris teks yang terpotong (tinggi baris < 15)."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())

    def _cek(self,ws):
        for r in range(1,ws.max_row+1):
            text=ws.cell(r,1).value or ws.cell(r,2).value
            if text:
                self.assertGreaterEqual(ws.row_dimensions[r].height or 15,15,f'{ws.title} baris {r} terpotong: {text}')

    def test_baris_petunjuk_tidak_terpotong(self):
        from openpyxl import Workbook, load_workbook
        from .excel_petunjuk import write_guide_sheet
        from .kaprodi_import import build_curriculum_template
        self._cek(load_workbook(io.BytesIO(build_curriculum_template()))['Petunjuk'])
        wb=Workbook()
        write_guide_sheet(wb,'Uji',['Paragraf sebelum jarak.','','BAGIAN','1. Langkah sebelum jarak.','','- Butir terakhir.'])
        self._cek(wb['Petunjuk'])


class TemplateExcelBaruTests(TestCase):
    """Bimbingan 10 Des 2026: Excel Kaprodi satu berkas, RPS satu sheet, nilai satu tab."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('tx-kaprodi');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('tx-dosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')
        cls.gpm=User.objects.create_user('tx-gpm');LoginProfile.objects.create(user=cls.gpm,domain_user_id='U03')

    def _get(self,user,url):
        from openpyxl import load_workbook
        self.client.force_login(user)
        response=self.client.get(url);self.assertEqual(response.status_code,200)
        return load_workbook(io.BytesIO(response.content))

    def _post(self,user,url,wb,**fields):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buffer=io.BytesIO();wb.save(buffer)
        self.client.force_login(user)
        return self.client.post(url,{**fields,'berkas':SimpleUploadedFile('berkas.xlsx',buffer.getvalue())},follow=True)

    @staticmethod
    def _fill(ws,rows):
        ws.delete_rows(2,ws.max_row)
        for row in rows:ws.append(row)

    @staticmethod
    def _section_rows(ws,name):
        """Nomor baris isian bagian [name] pada sheet RPS_Kelas."""
        rows,inside,header=[],False,False
        for r in range(1,ws.max_row+1):
            first=ws.cell(row=r,column=1).value
            if isinstance(first,str) and first.startswith('['):
                if inside:break
                inside=first==f'[{name}]';header=inside;continue
            if inside and header:header=False;continue
            if inside:rows.append(r)
        return rows

    def test_kerangka_dan_target_dalam_satu_berkas(self):
        wb=self._get(self.kaprodi,'/kurikulum/template/kerangka/')
        self.assertTrue(any(dv.formula1.startswith('=CPL!') for dv in wb['Pemetaan_CPL'].data_validations.dataValidation))
        self._fill(wb['Kurikulum'],[['KUR-SATU',1,144]])
        self._fill(wb['MataKuliah'],[['SAT101','Satu Berkas',3,1]])
        self._fill(wb['CPL'],[['CPL-01','Menganalisis'],['CPL-02','Merancang']])
        self._fill(wb['Pemetaan_CPL'],[['SAT101','CPL-01',0.2,'Inti mata kuliah'],['SAT101','CPL-02',0.1,'Tugas rancangan']])
        self._fill(wb['Target'],[['CPL-01','2020/2021 GANJIL',70,75],['CPL-02',None,None,None]])
        response=self._post(self.kaprodi,'/kurikulum/impor/',wb,aksi='periksa',program='PRG01')
        self.assertContains(response,'1 target CPL');self.assertFalse(Curriculum.objects.filter(code='KUR-SATU').exists())
        response=self._post(self.kaprodi,'/kurikulum/impor/',wb,aksi='impor',program='PRG01')
        self.assertContains(response,'Impor berhasil')
        target=OutcomeTarget.objects.get(cpl__curriculum__code='KUR-SATU')
        self.assertEqual((target.cpl.code,target.period.code,target.threshold,target.target_percent),('CPL-01','2020/2021 GANJIL',70,75))
        # Kode CPL di Target harus ada di sheet CPL; seluruh berkas ditolak.
        self._fill(wb['Kurikulum'],[['KUR-SATU',2,144]]);self._fill(wb['Target'],[['CPL-99','2020/2021 GANJIL',70,75]])
        response=self._post(self.kaprodi,'/kurikulum/impor/',wb,aksi='impor',program='PRG01')
        self.assertContains(response,'kode_cpl &quot;CPL-99&quot; tidak ada di sheet CPL')
        self.assertFalse(Curriculum.objects.filter(code='KUR-SATU',version=2).exists())

    def test_rps_satu_sheet_dengan_pilihan_dan_sel_terkunci(self):
        wb=self._get(self.teacher,'/classes/K66/template/rps/')
        ws=wb['RPS_Kelas']
        self.assertEqual(wb.sheetnames,['RPS_Kelas']);self.assertTrue(ws.protection.sheet)
        self.assertTrue(ws.data_validations.dataValidation)
        first=self._section_rows(ws,'CPMK_CPL')[0]
        self.assertFalse(ws.cell(row=first,column=2).protection.locked)
        self.assertTrue(ws.cell(row=first-1,column=2).protection.locked)  # judul kolom dikunci
        response=self._post(self.teacher,'/classes/K66/aksi/',wb,aksi='impor_rps')
        self.assertContains(response,'RPS versi 2 tersimpan sebagai Draft')
        ws.cell(row=first,column=2,value='CPL-99')
        response=self._post(self.teacher,'/classes/K66/aksi/',wb,aksi='impor_rps')
        self.assertContains(response,'Impor ditolak');self.assertContains(response,'CPL &quot;CPL-99&quot;')
        self.assertFalse(Rps.objects.filter(class_ref_id='K66',version=3).exists())

    def test_nilai_satu_tab_mengikuti_tabel_score(self):
        self._post(self.teacher,'/classes/K66/aksi/',self._get(self.teacher,'/classes/K66/template/rps/'),aksi='impor_rps')
        self.client.force_login(self.teacher);self.client.post('/classes/K66/aksi/',{'aksi':'ajukan_rps'})
        self.client.force_login(self.gpm);self.client.post('/classes/K66/aksi/',{'aksi':'verifikasi_rps'})
        wb=self._get(self.teacher,'/classes/K66/template/nilai/')
        self.assertEqual(wb.sheetnames,['Nilai'])
        ws=wb['Nilai']
        header_row=next(r for r in range(1,15) if ws.cell(row=r,column=1).value=='nim')
        self.assertEqual([c.value for c in ws[header_row]],['nim','nama','kode_asesmen','asesmen','skor_maks','nilai'])
        rows=range(header_row+1,ws.max_row+1)
        self.assertFalse(ws.cell(row=header_row+1,column=6).protection.locked)
        self.assertTrue(ws.cell(row=header_row+1,column=1).protection.locked)
        for r in rows:ws.cell(row=r,column=6,value=80)
        response=self._post(self.teacher,'/classes/K66/aksi/',wb,aksi='impor_nilai')
        self.assertContains(response,f'Nilai tersimpan sebagai Draft: {len(rows)} baru')
        ws.cell(row=header_row+1,column=6,value=1000)
        response=self._post(self.teacher,'/classes/K66/aksi/',wb,aksi='impor_nilai')
        self.assertContains(response,'Impor ditolak')


class KeputusanArTests(TestCase):
    """Keputusan pengguna 10 Des 2026 atas arahan dosen: AR-21, AR-27, AR-33/34, AR-52/55, AR-58."""
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo',stdout=io.StringIO())
        User=get_user_model()
        cls.kaprodi=User.objects.create_user('ar-kaprodi');LoginProfile.objects.create(user=cls.kaprodi,domain_user_id='U01')
        cls.teacher=User.objects.create_user('ar-dosen');LoginProfile.objects.create(user=cls.teacher,domain_user_id='U02')

    def _wb(self,url):
        from openpyxl import load_workbook
        return load_workbook(io.BytesIO(self.client.get(url).content))

    def _post(self,url,wb,**fields):
        from django.core.files.uploadedfile import SimpleUploadedFile
        buffer=io.BytesIO();wb.save(buffer)
        return self.client.post(url,{**fields,'berkas':SimpleUploadedFile('b.xlsx',buffer.getvalue())},follow=True)

    def _frame(self,code,cohorts=None,weight=0.2):
        self.client.force_login(self.kaprodi)
        wb=self._wb('/kurikulum/template/kerangka/')
        def fill(ws,rows):
            ws.delete_rows(2,ws.max_row)
            for row in rows:ws.append(row)
        fill(wb['Kurikulum'],[[code,1,144,cohorts]])
        fill(wb['MataKuliah'],[[f'{code}-MK','Mata Kuliah AR',3,1]])
        fill(wb['CPL'],[['CPL-01','Menganalisis']])
        fill(wb['Pemetaan_CPL'],[[f'{code}-MK','CPL-01',weight,'Inti']])
        fill(wb['Target'],[])
        return wb

    def test_ar21_kontribusi_paling_besar_1(self):
        response=self._post('/kurikulum/impor/',self._frame('KUR-AR21',weight=1.5),aksi='impor',program='PRG01')
        self.assertContains(response,'kontribusi harus angka lebih dari 0 dan paling besar 1')
        self.assertFalse(Curriculum.objects.filter(code='KUR-AR21').exists())

    def test_ar27_angkatan_dari_excel_langsung_tertaut(self):
        wb=self._frame('KUR-AR27',cohorts='2031; 2032')
        self.assertEqual([c.value for c in wb['Kurikulum'][1]],['kode','versi','anggaran_poin','angkatan'])
        response=self._post('/kurikulum/impor/',wb,aksi='periksa',program='PRG01')
        self.assertContains(response,'angkatan 2031, 2032 ditautkan')
        self.assertFalse(Cohort.objects.filter(entry_year=2031).exists())  # Periksa tidak menyimpan
        response=self._post('/kurikulum/impor/',wb,aksi='impor',program='PRG01')
        cur=Curriculum.objects.get(code='KUR-AR27')
        self.assertEqual(sorted(Cohort.objects.filter(curriculum=cur).values_list('entry_year',flat=True)),[2031,2032])
        response=self._post('/kurikulum/impor/',self._frame('KUR-AR27B',cohorts='dua ribu'),aksi='impor',program='PRG01')
        self.assertContains(response,'angkatan &quot;dua ribu&quot; harus tahun')

    def test_ar33_rps_langsung_terverifikasi_oleh_aplikasi_verifikator(self):
        self.client.force_login(self.teacher)
        response=self._post('/classes/K66/aksi/',self._wb('/classes/K66/template/rps/'),aksi='impor_rps')
        self.assertContains(response,'tersimpan sebagai Draft')
        response=self.client.post('/classes/K66/aksi/',{'aksi':'ajukan_rps'},follow=True)
        self.assertContains(response,'langsung terverifikasi')
        rps=Rps.objects.filter(class_ref_id='K66').order_by('-version').first()
        self.assertEqual((rps.status,rps.verified_by_id),('Verified','SYS-VERIFIKATOR'))
        self.assertNotEqual(rps.author_id,rps.verified_by_id)
        self.assertEqual(self.client.get('/classes/K66/template/nilai/').status_code,200)

    def test_ar52_filter_semester_kumulatif_di_radar_mahasiswa(self):
        from .services import student_semesters
        self.client.force_login(self.kaprodi)
        student=Student.objects.get(nim='2020IF001')
        semesters=student_semesters(student)
        self.assertTrue(semesters)
        full=self.client.get('/students/2020IF001/cpl/')
        self.assertEqual(full.context['selected_semester'],0);self.assertContains(full,'Capaian sampai')
        first=self.client.get(f'/students/2020IF001/cpl/?semester={semesters[0]}')
        self.assertEqual(first.context['selected_semester'],semesters[0])
        self.assertEqual(self.client.get('/students/2020IF001/cpl/?semester=99').context['selected_semester'],0)

    def test_ar58_nama_data_akademik(self):
        self.client.force_login(self.kaprodi)
        page=self.client.get('/kurikulum/CUR1/')
        self.assertContains(page,'Data Akademik');self.assertNotContains(page,'Data dasar')
