import io
from decimal import Decimal, ROUND_HALF_UP
from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.exceptions import ValidationError, PermissionDenied
from django.test import TestCase
from django.utils import timezone
from .models import *
from .services import (
    build_student_cpl_profile, calculate_class, close_cqi, release_score,
    imported_semester_for_period,
    measured_cpl_value, sum_weighted_course_contributions, verify_rps,
)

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
        self.assertContains(response,'Dashboard capaian CPL')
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
        return load_workbook(io.BytesIO(response.content))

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
        self.assertEqual(wb.sheetnames,['Petunjuk','RPS','Pertemuan','CPMK','CPMK_CPL','Asesmen','Asesmen_CPMK','Daftar_CPL'])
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
        self.assertContains(response,'setelah RPS diverifikasi GPM')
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
