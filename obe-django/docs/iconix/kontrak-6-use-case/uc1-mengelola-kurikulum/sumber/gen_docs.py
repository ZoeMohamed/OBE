"""Bangkitkan teks-use-case.md dan jejak-uc1.md dari sumber yang sama dengan diagram."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from codeloc import block, func, line, test, within  # noqa: E402
from uc1_text import ALL as TEXT, ALTERNATIF, LABEL, PRASYARAT, UTAMA  # noqa: E402
import spec_robustness_uc1 as R  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
MSG = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/tmp/room1/render')  # pesan-*.json dari spec_sequence_uc1.py


def expand(refs):
    out = []
    for part in refs.replace(' ', '').split('·'):
        m = re.match(r'(\d+[a-z]?)\.(\d+)–\1\.(\d+)$', part)
        if m:
            out += [f'{m.group(1)}.{i}' for i in range(int(m.group(2)), int(m.group(3)) + 1)]
        elif part:
            out.append(part)
    return out


# ------------------------------------------------------------------ teks use case
def sentences(items):
    return '\n'.join(f'- **{sid}** {text} {lab}' for sid, text, lab in items)


teks = [
    '# Teks Use Case UC1 — Mengelola Kurikulum',
    '',
    '| | |',
    '|---|---|',
    '| Kode | UC1 |',
    '| Aktor | Kaprodi |',
    '| Tujuan | Menyiapkan kerangka kurikulum yang menjadi dasar semua perhitungan: mata kuliah, CPL, pemetaan mata '
    'kuliah ke CPL, ambang dan target CPL, serta angkatan pemakai kurikulum |',
    '| Pemicu | Ada kurikulum baru, atau versi baru dari kurikulum yang sudah ada |',
    '| Sumber | Kontrak 6 use case §6 UC1 (`../README.md`), baseline arahan AR-01..AR-58 '
    '(`../../baseline-bimbingan-20261210/README.md`), dan kode `obe/kaprodi_*.py` per 10 Des 2026 malam |',
    '| Format | Rosenberg: alur utama (*basic course*) dan alur alternatif (*alternate course*). Setiap kalimat bernomor '
    'agar bisa ditelusuri di robustness, sequence, dan `jejak-uc1.md` |',
    '',
    '## Cara membaca',
    '',
    '- Nomor kalimat = `langkah.urutan` (contoh 4.2). Alur alternatif memakai huruf: 4a.1 berarti kalimat pertama '
    'alternatif "a" dari langkah 4.',
    '- Nama yang dipakai di diagram ditulis persis sama di kalimat: **boundary** berbahasa Indonesia (Halaman …, '
    'Form …) dan **entity** berbahasa Inggris sesuai kode (Curriculum, Cpl, …). Lihat glosarium di bawah.',
    '- Label sumber di akhir kalimat:',
    '  - **[B]** tertulis di dokumen kebutuhan/kontrak use case (`../README.md` §3 dan §6);',
    '  - **[P AR-xx]** arahan pembimbing, kodenya dari baseline bimbingan 10 Des 2026;',
    '  - **[D]** konsep OBE umum;',
    '  - **[I]** hanya ada di kode, perlu konfirmasi bila dijadikan aturan bisnis.',
    '',
    '## Glosarium nama di diagram',
    '',
    '| Nama di teks dan diagram | Jenis | Artinya |',
    '|---|---|---|',
    '| Halaman Beranda | boundary | Beranda Kaprodi berisi tombol fitur (`/`) |',
    '| Halaman Daftar Kurikulum | boundary | Menu Kurikulum (`/kurikulum/`) |',
    '| Berkas Template Kurikulum | boundary | Excel kerangka + target + angkatan, satu berkas (AR-24) |',
    '| Form Unggah Kurikulum | boundary | Isian program studi, berkas, tombol Periksa dan Impor di halaman Kurikulum |',
    '| Pesan Hasil Periksa/Impor | boundary | Kotak pesan hijau/merah/kuning di atas halaman setelah Periksa atau Impor |',
    '| Halaman Detail Kurikulum | boundary | `/kurikulum/<id>/` |',
    '| Form Edit Target | boundary | `/kurikulum/<id>/target/edit/` |',
    '| Form Tautkan Angkatan | boundary | Isian tahun masuk + tombol Tautkan angkatan di Halaman Detail Kurikulum |',
    '| Program | entity | Program studi (`obe_program`) |',
    '| Curriculum | entity | Kurikulum berversi (`obe_curriculum`) |',
    '| Course | entity | Mata kuliah (`obe_course`) |',
    '| CurriculumCourse | entity | Penempatan mata kuliah di kurikulum + semester (`obe_curriculum_course`) |',
    '| Cpl | entity | Capaian pembelajaran lulusan (`obe_cpl`) |',
    '| CourseCplMap | entity | Pemetaan/bobot mata kuliah ke CPL (`obe_course_cpl_map`, kolom `contribution`, `rationale`) |',
    '| OutcomeTarget | entity | Ambang (`threshold`) dan target % (`target_percent`) per CPL per periode |',
    '| Period | entity | Periode akademik, mis. 2026/2027 GANJIL |',
    '| FormulaPolicy | entity | Kebijakan formula program yang menjadi acuan target |',
    '| Cohort | entity | Angkatan (tahun masuk) yang memakai kurikulum |',
    '',
    '## Prasyarat',
    '',
    sentences(PRASYARAT),
    '',
    'Login dan pemeriksaan hak akses bukan use case (AR-09). Di sequence, pemeriksaan hak hanya ditulis sebagai catatan.',
    '',
    '## Alur utama',
    '',
]
for step, title, items in UTAMA:
    teks += [f'**Langkah {step}. {title}**', '', sentences(items), '']
teks += ['## Alur alternatif', '']
for code, title, items in ALTERNATIF:
    teks += [f'**{code}. {title}**', '', sentences(items), '']
teks += [
    '## Hasil',
    '',
    '- **Setelah Impor:** satu Curriculum baru berstatus `Approved`, Course baru (atau Course lama dipakai ulang), '
    'CurriculumCourse, Cpl berstatus `Active`, CourseCplMap berstatus `Approved`, OutcomeTarget, dan Cohort dari kolom '
    'angkatan tersimpan. Jejak impor tercatat di log audit [I].',
    '- **Setelah Periksa:** tidak ada data yang berubah; Kaprodi hanya melihat ringkasan atau daftar galat.',
    '- **Setelah 6a:** OutcomeTarget yang diubah menyimpan nilai baru beserta penetap dan waktunya.',
    '- **Setelah 6b:** Cohort tertaut ke Curriculum.',
    '',
    '## Aturan isi berkas (ringkas, sesuai kode 10 Des 2026)',
    '',
    '| Sheet | Kolom | Tabel | Aturan | Sumber |',
    '|---|---|---|---|---|',
    '| Kurikulum | kode, versi, anggaran_poin, angkatan | `obe_curriculum`, `obe_cohort` | Tepat satu baris. Versi bilangan '
    'bulat ≥ 1; kode+versi belum dipakai. Anggaran poin > 0 (kosong = 144). angkatan boleh kosong; isinya tahun, '
    'dipisah titik koma (2028;2029) | [B] [P AR-27, AR-28] |',
    '| MataKuliah | kode, nama, sks, semester | `obe_course`, `obe_curriculum_course` | Kode unik di berkas. SKS > 0. '
    'Semester 1–8. Kode lama dipakai ulang bila nama dan SKS sama | [B] [P AR-19] |',
    '| CPL | kode, pernyataan | `obe_cpl` | Kode unik. Pernyataan wajib | [B] |',
    '| Pemetaan_CPL (dulu Bobot) | kode_mk, kode_cpl, kontribusi, alasan | `obe_course_cpl_map` | Kode dari dropdown dan '
    'harus ada. **Kontribusi > 0 dan ≤ 1.** Alasan wajib. Setiap pasangan sekali | [B] [P AR-20, AR-21, AR-22] |',
    '| Target | kode_cpl, periode, ambang, target | `obe_outcome_target` | kode_cpl ada di sheet CPL; periode dari dropdown; '
    'ambang dan target 0–100; satu CPL per periode sekali; baris tanpa periode dilewati | [B] [P AR-23, AR-24] |',
    '| Daftar_Periode | periode | `obe_period` | Rujukan dropdown, tidak dibaca saat impor | [I] |',
    '',
    '## Fitur di layar yang sama tetapi di luar teks UC1 (perlu konfirmasi)',
    '',
    'Fitur ini ada di kode dan terlihat di tangkapan layar, tetapi **tidak** ada di alur kontrak. Tidak digambar di '
    'robustness/sequence UC1 supaya diagram tetap sesedikit mungkin (AR-14).',
    '',
    '| Fitur | Kode | Status | Usulan |',
    '|---|---|---|---|',
    f'| Tombol **Edit kerangka**: revisi kurikulum lewat formulir web, disimpan sebagai versi baru | '
    f'`kaprodi_views.curriculum_edit` (kaprodi_views.py:{func("obe/kaprodi_views.py", "curriculum_edit")}) → '
    f'`kaprodi_edit.save_curriculum_revision` (kaprodi_edit.py:{func("obe/kaprodi_edit.py", "save_curriculum_revision")}) | '
    '[I] **Disembunyikan** (keputusan pengguna 11 Des 2026): tombolnya tidak tampil lagi di Halaman Detail Kurikulum '
    f'(`curriculum_detail.html:{line("templates/obe/curriculum_detail.html", "Edit kerangka")}`), rute `/kurikulum/<id>/edit/` tetap ada | '
    'Perubahan kerangka = impor versi baru (A-1, A-6, AR-27). Tidak digambar |',
    f'| **Target CPL**: unduh template target + Periksa/Impor terpisah di detail kurikulum | '
    f'`kaprodi_views.target_template`, `target_import`; `kaprodi_import.import_target_workbook` '
    f'(kaprodi_import.py:{func("obe/kaprodi_import.py", "import_target_workbook")}) | [I] **Dipertahankan** (keputusan '
    'pengguna 11 Des 2026) untuk target **periode baru**; Edit target (6a) hanya mengubah target yang sudah ada. Petunjuk '
    f'template sudah menjelaskannya (kaprodi_import.py:{block("obe/kaprodi_import.py", "Target yang sudah ada bisa diubah di web", "target untuk periode baru diunggah")}) | '
    'Belum masuk teks UC1 (sesedikit mungkin, AR-14). Bila Pak Edy meminta, jadikan alternatif 6c |',
    f'| **Data Akademik** (dulu "data dasar"): mahasiswa, kelas, pengampu, peserta, perwalian | '
    f'`kaprodi_views.basic_template`, `basic_import` | Asumsi A-4, pertanyaan Q2 kontrak | Tetap di luar UC1 sampai Q2 dijawab |',
    f'| **Dari workbook**: konversi workbook asesmen prodi ke template | `kaprodi_views.workbook_convert` '
    f'(kaprodi_views.py:{func("obe/kaprodi_views.py", "workbook_convert")}) | Disebut di kontrak §6 (Layar), AR-26 | '
    'Cara lain mengisi Berkas Template Kurikulum (langkah 3.1); tidak perlu diagram sendiri |',
    '| Bagian **Kelas** di Halaman Detail Kurikulum | `kaprodi_views._class_rows` | Hanya tampilan | Tidak dimasukkan ke 6.1 |',
    '',
    '## Hubungan dengan kontrak §6 UC1 (sudah disamakan 11 Des 2026)',
    '',
    '1. Langkah 4 kontrak dipecah menjadi kalimat 4.1–4.8 agar setiap pemeriksaan punya nomor sendiri di tabel jejak.',
    '2. Penautan angkatan dari kolom Excel (langkah 5 kontrak) ditulis sebagai **4.6 di alur utama**, karena tombol Periksa '
    'juga menjalankannya lalu membatalkannya (4.7). Keputusan pengguna 11 Des 2026.',
    '3. Galat angkatan (4d di kontrak) digabung ke 4a.1, karena perlakuannya sama: seluruh berkas ditolak.',
    '4. Alternatif 6b = menambah angkatan berikutnya setelah impor (AR-27).',
    '5. Batas kontribusi pemetaan > 0 dan ≤ 1 (AR-21). Template berisi baris contoh dummy (2.3).',
    '',
]
(OUT / 'teks-use-case.md').write_text('\n'.join(teks), encoding='utf-8')

# ------------------------------------------------------------------ tabel jejak
TAG = {'robustness-uc1-utama': 'RU', 'robustness-uc1-alternatif-6a-6b': 'RA'}
by_ref, which = {}, {}
CTL = {}  # nama control -> nomor kalimat dari kedua gambar
for dname, spec in R.DIAGRAMS:
    for key, n in spec['nodes'].items():
        name = n['label'].replace('\n', ' ')
        refs = expand(n.get('refs', ''))
        if n['kind'] == 'control':
            CTL.setdefault(name, [])
            CTL[name] += [r for r in refs if r not in CTL[name]]
        for ref in refs:
            slot = by_ref.setdefault(ref, {'boundary': [], 'control': [], 'entity': []})[n['kind']]
            if name not in slot:
                slot.append(name)
            which.setdefault(ref, set()).add(TAG[dname])

msgs = []
for fn, prefix in (('pesan-utama.json', 'U'), ('pesan-alternatif.json', 'A')):
    for r in json.loads((MSG / fn).read_text(encoding='utf-8')):
        r['prefix'] = prefix
        msgs.append(r)

SCREEN = {
    '1.1': '1', '1.2': '2', '2.1': '2', '2.2': '3', '2.3': '3', '3.1': '3b', '3.2': '4',
    '4.1': '4 → 5 (proses)', '4.2': '4 → 5 (proses)', '4.3': '4 → 5 (proses)', '4.4': '4 → 5 (proses)',
    '4.5': '4 → 5 (proses)', '4.6': '4 → 5 (proses)', '4.7': '5', '4.8': '5', '5.1': '5', '5.2': '6', '6.1': '6',
    '4a.1': '4a, 4a2', '4a.2': '4a, 4a2', '4a.3': '4', '4b.1': '4b', '4b.2': '4b', '4b.3': '4',
    '4c.1': '4c', '4c.2': '4c', '6a.1': '6a1', '6a.2': '6a2', '6a.3': '6a2', '6a.4': '6a3, 6a4', '6a.5': '6a4',
    '6a.6': '6a4', '6a.7': '6a3', '6b.1': '6b1', '6b.2': '6b2, 6b3', '6b.3': '6b2', '6b.4': '6b2, 6b3', '6b.5': '6b2, 6b3',
    'P1': '— (login, di luar UC)', 'P2': '2 (pilihan program)', 'P3': '3 (sheet Daftar_Periode)',
}
PRE_CODE = {
    'P1': f'kaprodi_import.py:{func("obe/kaprodi_import.py", "_require_kaprodi")} `_require_kaprodi`; '
          f'kaprodi_views.py:{func("obe/kaprodi_views.py", "_kaprodi_programs")} `_kaprodi_programs`; '
          f'permissions.py:{func("obe/permissions.py", "role_programs")} `role_programs`',
    'P2': f'kaprodi_import.py:{within("obe/kaprodi_import.py", "import_curriculum_workbook", "program = Program.objects", "Pilih program studi")}',
    'P3': f'kaprodi_import.py:{func("obe/kaprodi_import.py", "formula_for")} `formula_for`; '
          f'kaprodi_import.py:{func("obe/kaprodi_import.py", "_target_items")} `_target_items`',
}
PRE_TEST = {
    'P1': [test('KaprodiFlowTests.test_11_non_kaprodi_cannot_import'), test('KaprodiFlowTests.test_01_access_by_role')],
    'P2': [test('KaprodiFlowTests.test_01_access_by_role')],
    'P3': [test('KaprodiFlowTests.test_10_bad_or_duplicate_targets_are_rejected')],
}


def cell(values):
    seen = []
    for v in values:
        if v and v not in seen:
            seen.append(v)
    return '<br>'.join(seen) if seen else '—'


rows = ['| No kalimat | Layar storyboard | Boundary | Control | Entity | Pesan sequence | Fungsi kode (file:baris) | Tes |',
        '|---|---|---|---|---|---|---|---|']
order = [sid for sid, _, _ in PRASYARAT] + [sid for _, _, it in UTAMA + ALTERNATIF for sid, _, _ in it]
empty = []
for sid in order:
    ms = [m for m in msgs if sid in m['uc']]
    real = [m for m in ms if m['no'] != '—']
    rob = by_ref.get(sid, {'boundary': [], 'control': [], 'entity': []})
    if sid.startswith('P'):
        pesan = '— (prasyarat; catatan di U, setelah pesan 14)' if sid == 'P1' else '— (prasyarat)'
        kode, tes = PRE_CODE[sid], cell(PRE_TEST[sid])
        b = c = e = '— (prasyarat, tidak digambar)'
    else:
        pesan = cell([f'{m["prefix"]}{m["no"]} `{m["pesan"]}`' for m in real] +
                     [f'{m["prefix"]} {m["pesan"]}' for m in ms if m['no'] == '—' and not real])
        kode = cell([k for m in real for k in m['kode']])
        tes = cell([t for m in real for t in m['tes']])
        b, c, e = cell(rob['boundary']), cell(rob['control']), cell(rob['entity'])
        actor = TEXT[sid].startswith('Kaprodi')
        if c == '—':
            c = '— (aksi aktor; control ada di kalimat sesudahnya)' if actor else '—'
        if e == '—':
            e = '— (aksi aktor)' if actor else '— (tidak membaca/menulis entity)'
        if b == '—':
            b = '— (proses sistem; hasilnya tampil di kalimat berikutnya)'
        if kode == '—' and not real:
            kode = '— (aksi aktor; lihat pesan yang dirujuk catatan)'
        if tes == '—':
            tes = '— (alur kembali ke langkah 3.2; diuji oleh tes langkah itu)' if sid in ('4a.3', '4b.3') else '—'
    row = [f'{sid}<br>{"+".join(sorted(which.get(sid, [])))}' if sid in which else sid, SCREEN[sid], b, c, e, pesan, kode, tes]
    for name, x in zip(('no', 'layar', 'boundary', 'control', 'entity', 'pesan', 'kode', 'tes'), row):
        if x in ('', '—'):
            empty.append(f'{sid}:{name}')
    rows.append('| ' + ' | '.join(row) + ' |')

msg_rows = ['| No | Dari → Ke | Pesan di diagram | Control robustness | Fungsi kode (file:baris) | Tes |', '|---|---|---|---|---|---|']
NAME = {k: v[2] for k, v in {l[0]: l for l in __import__('spec_sequence_uc1').LL_MAIN + __import__('spec_sequence_uc1').LL_ALT}.items()}
for m in msgs:
    if m['no'] == '—':
        continue
    arah = NAME[m['dari']] if m['dari'] == m['ke'] else f'{NAME[m["dari"]]} → {NAME[m["ke"]]}'
    msg_rows.append(f'| {m["prefix"]}{m["no"]} | {arah} | `{m["pesan"]}` | {m["control"]} | {cell(m["kode"])} | {cell(m["tes"])} |')

ctl_rows = ['| Control (robustness) | Kalimat | Diwujudkan sebagai pesan | Pemilik operasi (lifeline penerima) |', '|---|---|---|---|']
for name, refs in CTL.items():
    ms = [m for m in msgs if m['control'] == name and m['no'] != '—']
    ctl_rows.append(f'| {name} | {" · ".join(refs)} | ' + ', '.join(f'{m["prefix"]}{m["no"]} `{m["pesan"]}`' for m in ms) +
                    ' | ' + ', '.join(dict.fromkeys(NAME[m['dari'] if m['ke'] == 'K' else m['ke']] for m in ms)) + ' |')

jejak = [
    '# Tabel jejak UC1 — Mengelola Kurikulum',
    '',
    'Tabel ini adalah **milestone** ICONIX (AR-12): setiap kalimat teks use case ditelusuri ke layar storyboard, '
    'elemen robustness, pesan sequence, kode, dan tes. Nomor baris diambil otomatis dari kode per 11 Des 2026 '
    '(setelah pembaruan AR-21, AR-27, AR-58 dan perbaikan 11 Des), jadi bisa berubah bila kode diedit lagi; '
    'bangkitkan ulang dengan skrip di `sumber/` (lihat README).',
    '',
    'Singkatan:',
    '- **Layar** = nomor gambar di `storyboard.md` (mis. `4a2` = `storyboard-04a2-galat-angkatan.png`).',
    '- **RU** = `robustness-uc1-utama.png` (alur utama, 4a, 4b, 4c); **RA** = `robustness-uc1-alternatif-6a-6b.png` (6a, 6b). '
    'Kode ini ditulis di bawah nomor kalimat.',
    '- **U12** = pesan nomor 12 di `sequence-uc1-utama.png`; **A5** = pesan nomor 5 di `sequence-uc1-alternatif-6a-6b.png`.',
    '- Semua berkas kode ada di `obe-django/obe/` kecuali templat (`obe-django/templates/obe/`). Tes ada di `obe-django/obe/tests.py`.',
    '',
    '## 1. Kalimat use case → semua artefak',
    '',
] + rows + [
    '',
    '## 2. Padanan nama pesan di diagram ↔ fungsi kode',
    '',
    'Nama operasi di diagram adalah nama rancangan berbahasa Indonesia (KV-2). Kode Django memakai nama lain. '
    'Tabel ini menjadi kamus keduanya. `{kelas}` = operasi tingkat kelas (KV-3), di class diagram ditandai `{static}`.',
    '',
] + msg_rows + [
    '',
    '## 3. Control robustness → operasi di sequence',
    '',
    'Control bukan kelas. Setiap control diwujudkan sebagai satu atau beberapa pesan; pemiliknya adalah lifeline '
    'penerima pesan itu (boundary atau entity).',
    '',
] + ctl_rows + ['']
(OUT / 'jejak-uc1.md').write_text('\n'.join(jejak), encoding='utf-8')
print('baris kosong:', empty or 'tidak ada')
