"""Sequence diagram UC1: (1) alur utama + 4a/4b/4c, (2) alternatif 6a dan 6b. Juga menulis daftar pesan untuk tabel jejak."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from codeloc import block, func, line, test, within  # noqa: E402
from iconix_draw import sequence  # noqa: E402
from uc1_text import ALL  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
OUT.mkdir(parents=True, exist_ok=True)
WORK = Path('/tmp/storyboard/render')  # berkas kerja sementara (daftar pesan untuk gen_docs.py)
KI, KV, KE = 'obe/kaprodi_import.py', 'obe/kaprodi_views.py', 'obe/kaprodi_edit.py'
DI, SV, PM = 'obe/dosen_import.py', 'obe/services.py', 'obe/permissions.py'
T_LIST, T_DETAIL = 'templates/obe/curriculum_list.html', 'templates/obe/curriculum_detail.html'


def uc(*ids):
    return [{'t': 'uc', 'id': i, 'text': ALL[i]} for i in ids]


def msg(a, b, label, ctl, code, tests=(), **kw):
    d = {'t': 'msg', 'a': a, 'b': b, 'label': label, 'ctl': ctl, 'code': code, 'tests': list(tests)}
    d.update(kw)
    return d


def self_(a, label, ctl, code, tests=(), **kw):
    d = {'t': 'self', 'a': a, 'label': label, 'ctl': ctl, 'code': code, 'tests': list(tests)}
    d.update(kw)
    return d


def ret(a, b, label):
    return {'t': 'ret', 'a': a, 'b': b, 'label': label}


def frag(kind, guard, **kw):
    d = {'t': 'frag', 'kind': kind, 'guard': guard}
    d.update(kw)
    return d


ELSE = lambda g: {'t': 'else', 'guard': g}  # noqa: E731
END = {'t': 'end'}


def note(over, text, **kw):
    d = {'t': 'note', 'over': over, 'text': text}
    d.update(kw)
    return d


def f(rel, name):
    return f'{rel.split("/")[-1]}:{func(rel, name)} `{name}`'


def w_(rel, fn, start, end=None):
    return f'{rel.split("/")[-1]}:{within(rel, fn, start, end)}'


def b_(rel, start, end=None, what=''):
    return f'{rel.split("/")[-1]}:{block(rel, start, end)}' + (f' {what}' if what else '')


# ------------------------------------------------------------------ alur utama
LL_MAIN = [
    ('K', 'actor', 'Kaprodi'),
    ('HB', 'boundary', 'Halaman Beranda'),
    ('HDK', 'boundary', 'Halaman Daftar Kurikulum'),
    ('BT', 'boundary', 'Berkas Template Kurikulum'),
    ('FU', 'boundary', 'Form Unggah Kurikulum'),
    ('PH', 'boundary', 'Pesan Hasil Periksa/Impor'),
    ('HD', 'boundary', 'Halaman Detail Kurikulum'),
    ('Program', 'entity', 'Program'),
    ('Curriculum', 'entity', 'Curriculum'),
    ('Course', 'entity', 'Course'),
    ('CurriculumCourse', 'entity', 'CurriculumCourse'),
    ('Cpl', 'entity', 'Cpl'),
    ('CourseCplMap', 'entity', 'CourseCplMap'),
    ('OutcomeTarget', 'entity', 'OutcomeTarget'),
    ('Period', 'entity', 'Period'),
    ('FormulaPolicy', 'entity', 'FormulaPolicy'),
    ('Cohort', 'entity', 'Cohort'),
]

T_FLOW = 'KaprodiFlowTests'
main = (
    uc('1.1') + [msg('K', 'HB', 'tekan Kurikulum', '—',
                     [b_('templates/obe/home_kaprodi.html', "url 'curriculum_list'"), f('obe/views.py', 'dashboard')],
                     ['KontrakEnamUseCaseTests.test_kaprodi_beranda_berisi_tombol_fitur'])]
    + uc('1.2') + [
        msg('HB', 'HDK', 'tampilkan(akun)', 'Tampilkan daftar kurikulum', [f(KV, 'curriculum_list')],
            [f'{T_FLOW}.test_01_access_by_role']),
        msg('HDK', 'Program', 'cari_milik_kaprodi(akun) {kelas}', 'Tampilkan daftar kurikulum',
            [b_(KV, 'import_programs = Program.objects'), f(KV, '_kaprodi_programs'), f(PM, 'role_programs')],
            [f'{T_FLOW}.test_01_access_by_role']),
        msg('HDK', 'Curriculum', 'cari_per_program(program) {kelas}', 'Tampilkan daftar kurikulum',
            [b_(KV, 'rows = (Curriculum.objects.filter', "order_by('program__code'")],
            [f'{T_FLOW}.test_01_access_by_role']),
        frag('loop', 'setiap Curriculum'),
        msg('HDK', 'Curriculum', 'hitung_ringkasan()', 'Tampilkan daftar kurikulum',
            [b_(KV, 'cur.course_count =', 'cur.weight_count =')], [f'{T_FLOW}.test_01_access_by_role']),
        END,
    ]
    + uc('2.1') + [msg('K', 'HDK', 'tekan Unduh template', '—', [b_(T_LIST, "url 'curriculum_template'")],
                       [f'{T_FLOW}.test_02_templates_download'])]
    + uc('2.2') + [msg('HDK', 'BT', '«create» buat()', 'Sediakan template',
                       [f(KV, 'curriculum_template'), f(KI, 'build_curriculum_template')],
                       [f'{T_FLOW}.test_02_templates_download'])]
    + uc('2.3') + [
        msg('BT', 'Period', 'cari_semua() {kelas}', 'Sediakan template',
            [b_(KI, "periods = list(Period.objects.order_by('starts_on'))")], [f'{T_FLOW}.test_02_templates_download']),
        self_('BT', 'isi_daftar_periode(periode)', 'Sediakan template',
              [b_(KI, 'today = timezone.localdate()', "_sheet(wb, 'Daftar_Periode'")],
              ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas']),
        self_('BT', 'pasang_dropdown()', 'Sediakan template', [f(KI, '_frame_dropdowns')],
              ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas']),
        ret('BT', 'K', 'berkas template .xlsx'),
    ]
    + uc('3.1') + [msg('K', 'BT', 'isi kerangka, target, angkatan (di luar sistem)', '—',
                       ['— (di luar sistem, asumsi A-1); contoh: uat/template-contoh/A-kerangka-kurikulum.xlsx'],
                       ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas',
                        'KeputusanArTests.test_ar27_angkatan_dari_excel_langsung_tertaut'])]
    + uc('3.2', '5.1') + [
        msg('K', 'FU', 'pilih program dan berkas, tekan Periksa (5.1: Impor)', '—',
            [b_(T_LIST, "action=\"{% url 'curriculum_import' %}\"", 'value="impor"'), f(KV, 'curriculum_import')],
            [f'{T_FLOW}.test_03_periksa_saves_nothing', f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit'],
            mid='m_submit'),
        self_('FU', 'validasi_isian()', 'Baca berkas', [f(KV, '_action'), f(KV, '_upload')],
              [f'{T_FLOW}.test_11_non_kaprodi_cannot_import']),
        msg('FU', 'Program', 'cari(id) {kelas}', 'Periksa kerangka',
            [b_(KI, 'program = Program.objects.filter(pk=program_id)', "raise ValidationError('Pilih program studi.')")],
            [f'{T_FLOW}.test_11_non_kaprodi_cannot_import']),
        note(['FU', 'Program'], 'Hak Kaprodi atas Program diperiksa di sini (_require_kaprodi). '
             'Ini prasyarat P1, tidak digambar sebagai pesan.', w=300, italic=True),
    ]
    + uc('4.1') + [self_('FU', 'baca_berkas(berkas)', 'Baca berkas',
                         [f(DI, '_open_workbook'), f(DI, '_read_table')], [f'{T_FLOW}.test_07_bad_weights_report_sheet_and_row'])]
    + uc('4.2') + [msg('FU', 'Curriculum', 'periksa_kerangka(program, isi) {kelas}', 'Periksa kerangka',
                       [f(KI, '_parse_frame'), f(KI, '_cohort_years')],
                       [f'{T_FLOW}.test_07_bad_weights_report_sheet_and_row', 'KeputusanArTests.test_ar21_kontribusi_paling_besar_1'])]
    + uc('4b.1') + [self_('Curriculum', 'cek_versi_ganda(program, kode, versi) {kelas}', 'Periksa kerangka',
                          [b_(KI, 'if code and version and version >= 1 and Curriculum.objects.filter(',
                              "'Perubahan dilakukan dengan versi baru.')")],
                          [f'{T_FLOW}.test_05_same_code_and_version_is_rejected'])]
    + uc('4.3') + [msg('Curriculum', 'Course', 'cari_kode_lama(program, kode) {kelas}', 'Periksa kerangka',
                       [b_(KI, 'existing = Course.objects.filter(program=program, code=code)',
                           "parsed['courses'][code] =")],
                       [f'{T_FLOW}.test_06_existing_course_reused_only_when_same'])]
    + uc('4.4') + [
        msg('FU', 'OutcomeTarget', 'periksa_target(baris, kode_cpl, program) {kelas}', 'Periksa target',
            [b_(KI, "if parsed is not None and 'Target' in wb.sheetnames:", "program.pk, errors)"),
             f(KI, '_target_items')],
            ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas']),
        msg('OutcomeTarget', 'Period', 'cari_kode(periode) {kelas}', 'Periksa target',
            [b_(KI, 'periods = {_period_key(p.code): p for p in Period.objects.all()}'),
             b_(KI, 'period = periods.get(_period_key(period_text))')],
            ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas']),
        msg('OutcomeTarget', 'FormulaPolicy', 'cari_berlaku(program, periode) {kelas}', 'Periksa target',
            [f(KI, 'formula_for'), b_(KI, 'formula = formula_for(program_id, period)')],
            [f'{T_FLOW}.test_09_target_import_saves_outcome_targets']),
        frag('alt', 'ada galat (4a, 4b)', span=('K', 'Cohort'), extra_right=60),
    ]
    + uc('4a.1', '4a.2', '4b.2') + [
        msg('FU', 'PH', 'tampilkan ulang Halaman Daftar Kurikulum dengan pesan galat', 'Tampilkan ringkasan/galat',
            [w_(KI, 'import_curriculum_workbook', 'if errors:', '_reject(errors)'), f(KI, '_reject'),
             w_(KV, 'curriculum_import', 'except ValidationError as exc:', "return redirect('curriculum_list')"), f(KV, '_rejected')],
            [f'{T_FLOW}.test_07_bad_weights_report_sheet_and_row', f'{T_FLOW}.test_05_same_code_and_version_is_rejected',
             'KonversiWorkbookTests.test_conversion_content_and_missing_parts_block_import'], mid='m_reject'),
    ]
    + uc('4a.3', '4b.3') + [
        note(['K', 'FU'], 'Kaprodi memperbaiki berkas (4b: menaikkan versi), lalu kembali ke pesan {m_submit}.', w=330),
        ELSE('tanpa galat'),
    ]
    + uc('4.5') + [
        msg('FU', 'Curriculum', '«create» buat(program, kode, versi, anggaran_poin, pemilik)', 'Simpan kurikulum',
            [b_(KI, 'curriculum = _save(Curriculum(', 'approved_at=now))')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('FU', 'Curriculum', 'simpan()', 'Simpan kurikulum', [f(KI, '_save')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        frag('loop', 'setiap baris MataKuliah'),
        frag('opt', 'kode belum terdaftar'),
        msg('FU', 'Course', '«create» buat(program, kode, nama, sks)', 'Simpan kurikulum',
            [b_(KI, 'if course is None:', 'new_courses += 1')], [f'{T_FLOW}.test_06_existing_course_reused_only_when_same']),
        msg('FU', 'Course', 'simpan()', 'Simpan kurikulum', [f(KI, '_save')],
            [f'{T_FLOW}.test_06_existing_course_reused_only_when_same']),
        END,
        msg('FU', 'CurriculumCourse', '«create» buat(kurikulum, course, semester)', 'Simpan kurikulum',
            [b_(KI, 'placed[code] = _save(CurriculumCourse(')], [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('FU', 'CurriculumCourse', 'simpan()', 'Simpan kurikulum', [f(KI, '_save')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        END,
        frag('loop', 'setiap baris CPL'),
        msg('FU', 'Cpl', '«create» buat(kurikulum, kode, pernyataan, pemilik)', 'Simpan kurikulum',
            [b_(KI, 'cpls = {code: _save(Cpl(', "for code, statement in parsed['cpls'].items()}")],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('FU', 'Cpl', 'simpan()', 'Simpan kurikulum', [f(KI, '_save')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        END,
        frag('loop', 'setiap baris Pemetaan_CPL'),
        msg('FU', 'CourseCplMap', '«create» buat(curriculum_course, cpl, kontribusi, alasan)', 'Simpan kurikulum',
            [b_(KI, "for w in parsed['weights']:", "version=1, status='Approved', rationale=w['rationale']))")],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('FU', 'CourseCplMap', 'simpan()', 'Simpan kurikulum', [f(KI, '_save')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        END,
        frag('loop', 'setiap baris Target yang berperiode'),
        msg('FU', 'OutcomeTarget', '«create» buat(cpl, periode, formula, ambang, target, penetap)', 'Simpan kurikulum',
            [b_(KI, 'for item in targets:', 'set_by=actor, set_at=now))')],
            ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas']),
        msg('FU', 'OutcomeTarget', 'simpan()', 'Simpan kurikulum', [f(KI, '_save')],
            ['TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas']),
        END,
    ]
    + uc('4.6') + [
        frag('loop', 'setiap tahun di kolom angkatan'),
        msg('FU', 'Cohort', 'tautkan_ke(kurikulum, tahun) {kelas}', 'Tautkan angkatan',
            [b_(KI, 'from .kaprodi_edit import link_cohort', 'linked.append(year)'), f(KE, 'link_cohort')],
            ['KeputusanArTests.test_ar27_angkatan_dari_excel_langsung_tertaut']),
        END,
        note(['Cpl', 'Cohort'], 'Rincian tautkan_ke() ada di sequence 6b. Bila Cohort menolak (punya riwayat '
             'akademik di kurikulum lain), seluruh berkas ditolak seperti pesan {m_reject} (4a).', w=420),
    ]
    + uc('4c.1') + [
        msg('FU', 'Cpl', 'cari_tanpa_pemetaan(kurikulum) {kelas}', 'Cari CPL tanpa pemetaan',
            [b_(KI, "measured = {w['cpl'] for w in parsed['weights']}", "warnings = [")],
            [f'{T_FLOW}.test_08_cpl_without_weight_is_only_a_warning']),
        msg('Cpl', 'CourseCplMap', 'ada_untuk(cpl) {kelas}', 'Cari CPL tanpa pemetaan',
            [b_(KI, "measured = {w['cpl'] for w in parsed['weights']}")],
            [f'{T_FLOW}.test_08_cpl_without_weight_is_only_a_warning']),
        note(['FU', 'PH'], 'Jejak impor dicatat lewat audit() ke AuditLog [I]; AuditLog di luar domain model.', w=300,
             italic=True),
        frag('alt', 'aksi = periksa'),
    ]
    + uc('4.7') + [self_('FU', 'batalkan_penyimpanan()', 'Batalkan penyimpanan (Periksa)',
                         [w_(KI, 'import_curriculum_workbook', 'if not terapkan:', "summary['curriculum'] = None")],
                         [f'{T_FLOW}.test_03_periksa_saves_nothing'])]
    + uc('4.8', '4c.2') + [msg('FU', 'PH', 'tampilkan_ringkasan(jumlah, peringatan)', 'Tampilkan ringkasan/galat',
                               [b_(KV, "n = result['counts']", "messages.warning(request, f'Peringatan: {text}')"),
                                'kaprodi_views.py:' + within(KV, 'curriculum_import', "return redirect('curriculum_list')", n=2)],
                               [f'{T_FLOW}.test_03_periksa_saves_nothing',
                                f'{T_FLOW}.test_08_cpl_without_weight_is_only_a_warning'])]
    + [ELSE('aksi = impor')]
    + uc('5.2') + [msg('FU', 'PH', 'tampilkan_ringkasan(jumlah, peringatan)', 'Tampilkan ringkasan/galat',
                       [b_(KV, "messages.success(request, f'Impor berhasil.")],
                       [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit'])]
    + uc('6.1') + [
        msg('FU', 'HD', 'tampilkan(kurikulum)', 'Tampilkan detail kurikulum',
            [b_(KV, "return redirect('curriculum_detail', pk=result['curriculum'].pk)"), f(KV, 'curriculum_detail')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('HD', 'Curriculum', 'cari(id) {kelas}', 'Tampilkan detail kurikulum', [f(KV, '_curriculum_or_404')],
            [f'{T_FLOW}.test_01_access_by_role']),
        msg('HD', 'CurriculumCourse', 'cari_per_kurikulum(kurikulum) {kelas}', 'Tampilkan detail kurikulum',
            [b_(KV, 'placed = list(CurriculumCourse.objects.filter(curriculum=cur)', ".order_by('semester', 'course__code'))")],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('CurriculumCourse', 'Course', 'baca_rincian()', 'Tampilkan detail kurikulum',
            [b_(KV, "placed = list(CurriculumCourse.objects.filter(curriculum=cur).select_related('course')"),
             b_(T_DETAIL, '{{ cc.course.code }}')],
            [f'{T_FLOW}.test_04_impor_saves_approved_rows_and_audit']),
        msg('HD', 'Cpl', 'cari_terbaru(kurikulum) {kelas}', 'Tampilkan detail kurikulum',
            [b_(KV, 'cpls = latest_cpls(cur)'), f(KI, 'latest_cpls')], [f'{T_FLOW}.test_01_access_by_role']),
        msg('HD', 'CourseCplMap', 'cari_disetujui(kurikulum) {kelas}', 'Tampilkan detail kurikulum',
            [b_(KV, 'weights = {}', 'rationales = sorted(')], [f'{T_FLOW}.test_01_access_by_role']),
        msg('HD', 'OutcomeTarget', 'cari_per_cpl(cpl) {kelas}', 'Tampilkan detail kurikulum',
            [b_(KV, 'targets = (OutcomeTarget.objects.filter(cpl__in=cpls)', ".order_by('period__starts_on', 'cpl__code'))")],
            [f'{T_FLOW}.test_09_target_import_saves_outcome_targets']),
        msg('HD', 'Cohort', 'cari_per_kurikulum(kurikulum) {kelas}', 'Tampilkan detail kurikulum',
            [b_(KV, "'cohorts': Cohort.objects.filter(curriculum=cur)")],
            ['KeputusanArTests.test_ar27_angkatan_dari_excel_langsung_tertaut']),
        END, END,
    ]
)

# ------------------------------------------------------------------ alternatif 6a dan 6b
LL_ALT = [
    ('K', 'actor', 'Kaprodi'),
    ('HD', 'boundary', 'Halaman Detail Kurikulum'),
    ('FET', 'boundary', 'Form Edit Target'),
    ('FTA', 'boundary', 'Form Tautkan Angkatan'),
    ('Curriculum', 'entity', 'Curriculum'),
    ('OutcomeTarget', 'entity', 'OutcomeTarget'),
    ('Cohort', 'entity', 'Cohort'),
]
T_ET, T_ED = 'EditTargetTests', 'KaprodiEditorTests'
alt = (
    [{'t': 'div', 'text': '6a — Kaprodi mengubah ambang atau target di web'}]
    + uc('6a.1') + [
        msg('K', 'HD', 'tekan Edit target', '—', [b_(T_DETAIL, "url 'target_edit' cur.pk")],
            [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots']),
        msg('HD', 'FET', 'tampilkan(kurikulum)', 'Tampilkan target', [f(KV, 'target_edit')],
            [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots']),
    ]
    + uc('6a.2') + [msg('FET', 'OutcomeTarget', 'cari_per_kurikulum(kurikulum) {kelas}', 'Tampilkan target',
                        [b_(KV, 'targets = list(OutcomeTarget.objects.filter(cpl__curriculum=cur)', ".order_by('period__starts_on', 'cpl__code'))")],
                        [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots'])]
    + uc('6a.3') + [msg('K', 'FET', 'ubah ambang/target, isi alasan, tekan Simpan perubahan', '—',
                        [b_('templates/obe/target_edit.html', '<form method="post">', 'Simpan perubahan'),
                         w_(KV, 'target_edit', "if request.method == 'POST':", 'count = update_targets(')],
                        [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots'])]
    + uc('6a.4') + [
        self_('FET', 'validasi_isian()', 'Ubah target',
              [b_(KE, "reason = (reason or '').strip()", "raise ValidationError('Alasan perubahan wajib diisi.')"),
               b_(KE, 'new = (Decimal(str(threshold)', "ambang dan target harus angka.')")],
              [f'{T_ET}.test_rejects_empty_reason_bad_values_and_non_kaprodi']),
        frag('loop', 'setiap target di form'),
        msg('FET', 'OutcomeTarget', 'periksa_perubahan(ambang, target)', 'Ubah target',
            [b_(KE, 'if not all(v.is_finite() and 0 <= v <= 100 for v in new):', "raise ValidationError('Tidak ada nilai yang berubah.')")],
            [f'{T_ET}.test_rejects_empty_reason_bad_values_and_non_kaprodi']),
        END,
        frag('alt', 'ada galat atau tidak ada nilai yang berubah'),
    ]
    + uc('6a.7') + [msg('FET', 'K', 'tampilkan ulang Form Edit Target dengan pesan galat', 'Ubah target',
                        [w_(KV, 'target_edit', 'except ValidationError as exc:', 't.threshold, t.target_percent = changes[t.pk]'),
                         b_(KV, "return render(request, 'obe/target_edit.html'")],
                        [f'{T_ET}.test_rejects_empty_reason_bad_values_and_non_kaprodi'], label_at='right')]
    + [ELSE('valid')]
    + uc('6a.5') + [
        frag('loop', 'setiap target yang berubah'),
        msg('FET', 'OutcomeTarget', 'ubah_nilai(ambang, target, penetap)', 'Ubah target',
            [b_(KE, 't.threshold, t.target_percent, t.set_by, t.set_at = threshold, percent, actor, now')],
            [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots']),
        msg('FET', 'OutcomeTarget', 'simpan()', 'Ubah target', [b_(KE, 't.full_clean(); t.save()')],
            [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots']),
        END,
        note(['FET', 'OutcomeTarget'], 'Nilai lama dicatat lewat audit() ke AuditLog [I].', w=260, italic=True),
    ]
    + uc('6a.6') + [
        msg('FET', 'HD', 'tampilkan(kurikulum, "n target CPL diperbarui")', 'Tampilkan detail kurikulum',
            [b_(KV, "messages.success(request, f'{count} target CPL diperbarui.", "return redirect('curriculum_detail', pk=cur.pk)")],
            [f'{T_ET}.test_edit_records_audit_and_keeps_snapshots'], label_at='right'),
        END,
        {'t': 'div', 'text': '6b — Kaprodi menambah angkatan setelah impor'},
    ]
    + uc('6b.1') + [msg('K', 'FTA', 'isi tahun masuk, tekan Tautkan angkatan', '—',
                        [b_(T_DETAIL, "action=\"{% url 'curriculum_cohort' cur.pk %}\"", 'Tautkan angkatan</button>'),
                         f(KV, 'curriculum_cohort')],
                        [f'{T_ED}.test_cohort_link_is_idempotent_and_audited'])]
    + uc('6b.2') + [
        self_('FTA', 'validasi_isian()', 'Tautkan angkatan',
              [b_(KE, 'class CohortLinkForm', "widget=forms.NumberInput"), b_(KE, 'if not 1900 <= entry_year <= 9999:')],
              [f'{T_ED}.test_cohort_link_is_idempotent_and_audited']),
        msg('FTA', 'Cohort', 'tautkan_ke(kurikulum, tahun) {kelas}', 'Tautkan angkatan',
            [b_(KV, "cohort, changed = link_cohort(request.user, cur.pk"), f(KE, 'link_cohort')],
            [f'{T_ED}.test_cohort_link_is_idempotent_and_audited']),
        msg('Cohort', 'Curriculum', 'cek_sah()', 'Tautkan angkatan',
            [b_(KE, "if cur.status not in ('Approved', 'Active'):", "sudah sah.')")],
            [f'{T_ED}.test_gpm_and_other_program_cannot_write']),
    ]
    + uc('6b.3') + [self_('Cohort', 'cari(program, tahun) {kelas}', 'Tautkan angkatan',
                          [b_(KE, 'cohort = Cohort.objects.select_for_update().filter(program=cur.program')],
                          [f'{T_ED}.test_cohort_link_is_idempotent_and_audited'])]
    + uc('6b.4') + [
        frag('opt', 'Cohort ada dan tertaut ke kurikulum lain'),
        self_('Cohort', 'cek_riwayat_akademik()', 'Tautkan angkatan',
              [b_(KE, 'if cohort and (Student.objects.filter(cohort=cohort)', "konteks riwayat akademik.')")],
              [f'{T_ED}.test_used_cohort_cannot_move_but_empty_cohort_can']),
        END,
        frag('opt', 'Curriculum sah dan Cohort boleh ditautkan'),
        frag('opt', 'Cohort belum ada'),
        self_('Cohort', '«create» buat(program, tahun, status=Active)', 'Tautkan angkatan',
              [b_(KE, 'if cohort is None:', "cohort = Cohort(program=cur.program, entry_year=entry_year, status='Active')")],
              [f'{T_ED}.test_used_cohort_cannot_move_but_empty_cohort_can']),
        END,
        self_('Cohort', 'tautkan(kurikulum)', 'Tautkan angkatan', [b_(KE, 'cohort.curriculum = cur')],
              [f'{T_ED}.test_cohort_link_is_idempotent_and_audited']),
        self_('Cohort', 'simpan()', 'Tautkan angkatan', [b_(KE, 'cohort.full_clean()', 'cohort.save()')],
              [f'{T_ED}.test_cohort_link_is_idempotent_and_audited']),
        END,
        ret('Cohort', 'FTA', 'hasil: tertaut / sudah tertaut / galat'),
        frag('alt', 'galat'),
    ]
    + uc('6b.5') + [
        msg('FTA', 'HD', 'tampilkan ulang Halaman Detail Kurikulum dengan pesan galat', 'Tampilkan detail kurikulum',
            [w_(KV, 'curriculum_cohort', 'except ValidationError as exc:', 'messages.error(request, error)'),
             w_(KV, 'curriculum_cohort', "return redirect('curriculum_detail', pk=cur.pk)")],
            [f'{T_ED}.test_used_cohort_cannot_move_but_empty_cohort_can'], label_at='right'),
        ELSE('tertaut atau sudah tertaut'),
        msg('FTA', 'HD', 'tampilkan(kurikulum, pesan)', 'Tampilkan detail kurikulum',
            [b_(KV, "messages.success(request, f'Angkatan {cohort.entry_year}")],
            [f'{T_ED}.test_cohort_link_is_idempotent_and_audited'], label_at='right'),
        END,
    ]
)


def number(steps):
    """Nomor pesan seperti di gambar, lalu isi {mid} di catatan."""
    n, ids = 0, {}
    for st in steps:
        if st['t'] in ('msg', 'self'):
            n += 1
            st['num_pre'] = n
            if st.get('mid'):
                ids[st['mid']] = n
    for st in steps:
        if st['t'] == 'note':
            st['text'] = st['text'].format(**ids)
    return steps


def export(steps, name):
    """Setiap pesan mendapat kalimat use case yang sedang berlaku (kalimat terakhir di margin di atasnya)."""
    rows, pending, current = [], [], []
    for st in steps:
        if st['t'] == 'uc':
            pending.append(st['id'])
            continue
        if pending and st['t'] in ('msg', 'self', 'note', 'ret'):
            current, pending = pending, []
        if st['t'] in ('msg', 'self'):
            rows.append({'no': st['num_pre'], 'uc': list(current), 'dari': st['a'], 'ke': st.get('b', st['a']),
                         'pesan': st['label'], 'control': st['ctl'], 'kode': st['code'], 'tes': [test(t) for t in st['tests']]})
        elif st['t'] == 'note':
            rows.append({'no': '—', 'uc': list(current), 'dari': '', 'ke': '', 'pesan': 'catatan: ' + st['text'],
                         'control': '—', 'kode': [], 'tes': []})
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f'{name}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')


SPEC_MAIN = {
    'title': 'Sequence diagram UC1 Mengelola Kurikulum — alur utama + alternatif 4a, 4b, 4c',
    'subtitle': 'Lifeline = aktor, boundary, dan entity dari robustness. Control menjadi pesan/operasi. '
                '{kelas} = operasi tingkat kelas (KV-3). Hitam putih.',
    'lifelines': LL_MAIN, 'steps': number(main), 'margin': 430, 'gap': 122,
    'gaps': {'HB': 120, 'Program': 150}, 'right': 230,
}
SPEC_ALT = {
    'title': 'Sequence diagram UC1 Mengelola Kurikulum — alternatif 6a (Edit target) dan 6b (Tautkan angkatan)',
    'subtitle': 'Lanjutan dari Halaman Detail Kurikulum (langkah 6). Hitam putih.',
    'lifelines': LL_ALT, 'steps': number(alt), 'margin': 430, 'gap': 190,
    'gaps': {'Curriculum': 230}, 'right': 380,
}

if __name__ == '__main__':
    sequence(SPEC_MAIN, OUT / 'sequence-uc1-utama.png', OUT / 'sequence-uc1-utama.puml')
    sequence(SPEC_ALT, OUT / 'sequence-uc1-alternatif-6a-6b.png', OUT / 'sequence-uc1-alternatif-6a-6b.puml')
    export(main, 'pesan-utama')
    export(alt, 'pesan-alternatif')
    print('ok')
