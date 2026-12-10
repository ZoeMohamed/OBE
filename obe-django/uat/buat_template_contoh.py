"""Membuat satu set template Excel contoh (sedikit data) dan membuktikan semuanya diterima aplikasi.

Setiap berkas dibuat dari pembuat template milik aplikasi, diisi data contoh, lalu diimpor
berurutan lewat halaman web (test client) pada SALINAN basis data:

    A kurikulum (kerangka + target + angkatan, satu berkas) → C data akademik → D RPS (satu sheet) → Ajukan (langsung terverifikasi)
    → E1 nilai (template) dan E2 nilai (ekspor SIAP) → rilis → hitung
    F workbook asesmen mini → konverter
    Berkas *-SALAH-* dibuat dari berkas valid dengan kesalahan disengaja, dan harus DITOLAK seluruhnya.

Pakai (basis data BARU yang terpisah, bukan salinan db.sqlite3):
    export DJANGO_SQLITE_PATH=/tmp/contoh.sqlite3
    .venv/bin/python manage.py migrate && .venv/bin/python manage.py seed_demo
    .venv/bin/python uat/buat_template_contoh.py
Format mengikuti bimbingan 10 Des 2026: Excel Kaprodi satu berkas, RPS satu sheet, nilai satu tab.
Hasil: uat/template-contoh/*.xlsx
"""
import io
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# CONTOH_OUT: arahkan hasil ke folder lain (dipakai saat membuat artefak ICONIX supaya tidak menimpa template-contoh).
OUT = Path(os.environ.get('CONTOH_OUT', ROOT / 'uat' / 'template-contoh'))
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
db = Path(os.environ.get('DJANGO_SQLITE_PATH', ROOT / 'db.sqlite3')).resolve()
if db == (ROOT / 'db.sqlite3').resolve():
    sys.exit('Tolak: jalankan pada SALINAN basis data (DJANGO_SQLITE_PATH), bukan db.sqlite3 acuan.')

import django  # noqa: E402
django.setup()
from django.contrib.auth import get_user_model  # noqa: E402
from django.core.files.uploadedfile import SimpleUploadedFile  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.utils import setup_test_environment  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402
from openpyxl.styles import Font  # noqa: E402

from obe.models import Achievement, CalculationRun, ClassSection, Curriculum  # noqa: E402

setup_test_environment()
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'B-target-cpl.xlsx').unlink(missing_ok=True)  # target kini ada di berkas A
(OUT / 'C-data-dasar-kelas.xlsx').unlink(missing_ok=True)  # diganti nama: C-data-akademik-kelas.xlsx (AR-58)

# Akun demo tanpa password (hanya basis data contoh ini; masuk lewat force_login).
from obe.models import LoginProfile  # noqa: E402
for username, domain in [('kaprodi', 'U01'), ('dosen', 'U02'), ('gpm', 'U03'), ('wali', 'U04'), ('mahasiswa', 'US001')]:
    account, _ = get_user_model().objects.get_or_create(username=username)
    LoginProfile.objects.get_or_create(user=account, defaults={'domain_user_id': domain})
client = Client()
results = []


def login(username):
    client.force_login(get_user_model().objects.get(username=username))


def wb_from(response):
    assert response.status_code == 200, response.status_code
    return load_workbook(io.BytesIO(response.content))


def clear(ws):
    if ws.max_row > 1:
        ws.delete_rows(2, ws.max_row)


def fill(ws, rows):
    clear(ws)
    for row in rows:
        ws.append(row)


def save(wb, name):
    path = OUT / name
    wb.save(path)
    return path.read_bytes()


def section_rows(ws, name):
    """Nomor baris isian bagian [name] pada sheet RPS_Kelas."""
    rows, inside, header = [], False, False
    for r in range(1, ws.max_row + 1):
        first = ws.cell(row=r, column=1).value
        if isinstance(first, str) and first.startswith('['):
            if inside:
                break
            inside = header = first == f'[{name}]'
            continue
        if inside and header:
            header = False
            continue
        if inside:
            rows.append(r)
    return rows


def fill_section(ws, name, rows):
    slots = section_rows(ws, name)
    assert len(rows) <= len(slots), (name, len(rows), len(slots))
    for r in slots:
        for c in range(2 if name == 'Pertemuan' else 1, 7):
            ws.cell(row=r, column=c).value = None
    for r, values in zip(slots, rows):
        for c, value in enumerate(values, start=1):
            ws.cell(row=r, column=c, value=value)


def post(url, data=None, **fields):
    if data is not None:
        fields['berkas'] = SimpleUploadedFile('berkas.xlsx', data)
    response = client.post(url, fields, follow=True)
    messages = [str(m) for m in response.context['messages']] if response.context else []
    ok = not any(m.startswith(('Impor ditolak', 'Konversi gagal')) for m in messages)
    results.append((url.split('/')[-2] or url, fields.get('aksi', ''), ok, messages[:2]))
    if not ok:
        raise SystemExit(f'GAGAL {url}: {messages}')
    return response


def salah(valid_name, name, change):
    """Salin berkas valid, sisipkan kesalahan yang disengaja, simpan sebagai berkas SALAH."""
    wb = load_workbook(OUT / valid_name)
    change(wb)
    return save(wb, name)


def post_ditolak(url, data, **fields):
    """Berkas SALAH harus ditolak seluruhnya, dengan pesan yang menunjuk sheet/baris."""
    fields['berkas'] = SimpleUploadedFile('berkas.xlsx', data)
    response = client.post(url, fields, follow=True)
    messages = [str(m) for m in response.context['messages']] if response.context else []
    ok = bool(messages) and messages[0].startswith('Impor ditolak')
    results.append(((url.split('/')[-2] or url) + ' (SALAH)', fields.get('aksi', ''), ok, messages[1:4]))
    if not ok:
        raise SystemExit(f'BERKAS SALAH TIDAK DITOLAK {url}: {messages}')
    return response


# ---------------------------------------------------------------- Kaprodi
login('kaprodi')
wb = wb_from(client.get('/kurikulum/template/kerangka/'))
fill(wb['Kurikulum'], [['KUR-UAT', 1, 144, 2028]])  # angkatan langsung ditautkan (AR-27)
fill(wb['MataKuliah'], [['IF001', 'Pemrograman', 3, 1],
                        ['UAT201', 'Uji Analisis Sistem', 3, 3],
                        ['UAT202', 'Uji Proyek Perangkat Lunak', 4, 5]])
fill(wb['CPL'], [['CPL-01', 'Menganalisis kebutuhan dan data'],
                 ['CPL-02', 'Merancang dan membangun solusi perangkat lunak']])
fill(wb['Pemetaan_CPL'], [['IF001', 'CPL-02', 0.1, 'Latihan membangun program'],
                   ['UAT201', 'CPL-01', 0.15, 'Analisis kebutuhan adalah inti mata kuliah'],
                   ['UAT201', 'CPL-02', 0.05, 'Sebagian tugas berupa rancangan'],
                   ['UAT202', 'CPL-02', 0.2, 'Proyek akhir membangun aplikasi']])
fill(wb['Target'], [['CPL-01', '2026/2027 GANJIL', 70, 75], ['CPL-02', '2026/2027 GANJIL', 65, 80]])
post('/kurikulum/impor/', save(wb, 'A-kerangka-kurikulum.xlsx'), aksi='impor', program='PRG01')
cur = Curriculum.objects.get(code='KUR-UAT', version=1)


def kurikulum_salah(wb):
    wb['Kurikulum']['B2'] = 2          # versi baru, supaya yang ditolak hanya kesalahan di bawah
    wb['MataKuliah']['D3'] = 9         # semester harus 1 sampai 8
    wb['Pemetaan_CPL']['C2'] = 1.5     # kontribusi paling besar 1 (AR-21)
    wb['Target']['C2'] = 120           # ambang 0 sampai 100


post_ditolak('/kurikulum/impor/', salah('A-kerangka-kurikulum.xlsx', 'A-SALAH-kerangka-kurikulum.xlsx', kurikulum_salah),
             aksi='periksa', program='PRG01')


wb = wb_from(client.get(f'/kurikulum/{cur.pk}/template/data-dasar/'))
fill(wb['Mahasiswa'], [[f'2028IF00{i}', f'Mahasiswa Contoh {i}', f'mhs2028{i}@example.invalid', 2028] for i in (1, 2, 3)])
fill(wb['Kelas'], [['2028-UAT201-A', 'UAT201', '2026/2027 GANJIL', 2028]])
fill(wb['Pengampu'], [['2028-UAT201-A', 'u2@example.invalid']])
fill(wb['Peserta'], [['2028-UAT201-A', f'2028IF00{i}'] for i in (1, 2, 3)])
fill(wb['Perwalian'], [[f'2028IF00{i}', 'u4@example.invalid', '2026-08-01', None] for i in (1, 2, 3)])
post(f'/kurikulum/{cur.pk}/impor-data-dasar/', save(wb, 'C-data-akademik-kelas.xlsx'), aksi='impor')
cl = ClassSection.objects.get(code='2028-UAT201-A')


def akademik_salah(wb):
    wb['Pengampu']['B2'] = 'tidak-terdaftar@example.invalid'  # bukan akun Dosen Pengampu
    wb['Peserta']['B2'] = '2028IF009'                          # NIM tidak ada


post_ditolak(f'/kurikulum/{cur.pk}/impor-data-dasar/',
             salah('C-data-akademik-kelas.xlsx', 'C-SALAH-data-akademik-kelas.xlsx', akademik_salah), aksi='periksa')

# ---------------------------------------------------------------- Dosen: RPS, GPM
login('dosen')
wb = wb_from(client.get(f'/classes/{cl.pk}/template/rps/'))
ws = wb['RPS_Kelas']
fill_section(ws, 'RPS', [['RPS Uji Analisis Sistem 2026/2027']])
topics = ['Pengantar analisis sistem', 'Pemangku kepentingan', 'Wawancara', 'Observasi', 'Kuesioner',
          'Kebutuhan fungsional', 'Kebutuhan nonfungsional', 'UTS', 'Use case', 'Skenario', 'Diagram aktivitas',
          'Prototipe', 'Validasi kebutuhan', 'Dokumen kebutuhan', 'Presentasi proyek', 'UAS']
fill_section(ws, 'Pertemuan', [[w, t, 'Ujian' if t in ('UTS', 'UAS') else 'Ceramah dan diskusi', 150]
                               for w, t in enumerate(topics, start=1)])
fill_section(ws, 'CPMK', [['CPMK-1', 'Mampu menganalisis kebutuhan pengguna', 'Cognitive', 4],
                          ['CPMK-2', 'Mampu merancang spesifikasi solusi', 'Cognitive', 5]])
fill_section(ws, 'CPMK_CPL', [['CPMK-1', 'CPL-01', 1, 'Analisis kebutuhan'], ['CPMK-2', 'CPL-02', 1, 'Perancangan solusi']])
fill_section(ws, 'Asesmen', [['A1', 'UTS Analisis Sistem', 'Exam', 0.4, 100, None],
                             ['A2', 'Proyek/UAS Analisis Sistem', 'Project', 0.6, 100, None]])
fill_section(ws, 'Asesmen_CPMK', [['A1', 'CPMK-1', 1], ['A2', 'CPMK-2', 1]])
post(f'/classes/{cl.pk}/aksi/', save(wb, 'D-rps-kelas.xlsx'), aksi='impor_rps')


def rps_salah(wb):
    ws = wb['RPS_Kelas']
    ws.cell(row=section_rows(ws, 'CPMK')[0], column=4, value=7)        # level_bloom 1 sampai 6
    ws.cell(row=section_rows(ws, 'Asesmen')[0], column=4, value=0.3)   # jumlah bobot asesmen jadi 0,9


post_ditolak(f'/classes/{cl.pk}/aksi/', salah('D-rps-kelas.xlsx', 'D-SALAH-rps-kelas.xlsx', rps_salah), aksi='impor_rps')
post(f'/classes/{cl.pk}/aksi/', aksi='ajukan_rps')  # langsung Verified oleh "Aplikasi Verifikator" (AR-33)
from obe.models import Rps  # noqa: E402
assert Rps.objects.filter(class_ref=cl).latest('version').status == 'Verified'

# ---------------------------------------------------------------- Dosen: nilai (3 bentuk)
login('dosen')
scores = {'2028IF001': (90, 88), '2028IF002': (80, 70), '2028IF003': (75, 50)}
wb = wb_from(client.get(f'/classes/{cl.pk}/template/nilai/'))
ws = wb['Nilai']
head = next(r for r in range(1, 15) if ws.cell(row=r, column=1).value == 'nim')
for row in range(head + 1, ws.max_row + 1):
    nim, code = ws.cell(row=row, column=1).value, ws.cell(row=row, column=3).value
    ws.cell(row=row, column=6, value=scores[nim][0 if code == 'A1' else 1])
data = save(wb, 'E1-nilai-template.xlsx')


def nilai_salah(wb):
    wb['Nilai'].cell(row=head + 1, column=6, value=120)  # di atas skor_maks 100


post_ditolak(f'/classes/{cl.pk}/aksi/', salah('E1-nilai-template.xlsx', 'E1-SALAH-nilai-template.xlsx', nilai_salah),
             aksi='impor_nilai')
post(f'/classes/{cl.pk}/aksi/', data, aksi='impor_nilai')

wb = Workbook(); ws = wb.active; ws.title = 'Nilai SIAP'
ws.append(['Mata Kuliah', ': UAT201 - Uji Analisis Sistem']); ws.append(['Tahun Ajaran', ': 2026'])
ws.append(['Semester', ': Gasal']); ws.append([])
ws.append(['No', 'NIM', 'Nama', 'Nilai Aktivitas Partisipatif', 'Nilai Hasil Proyek', 'Nilai Tugas', 'Nilai Quiz',
           'Nilai UTS', 'Nilai UAS', 'Nilai Akhir Angka', 'Nilai Akhir Huruf'])
for c in ws[5]:
    c.font = Font(bold=True)
for i, (nim, (uts, uas)) in enumerate(scores.items(), start=1):
    ws.append([i, nim, f'Mahasiswa Contoh {i}', 80, 82, 78, 75, uts, uas, round(uts * .4 + uas * .6, 2), 'B'])
ws.append([4, '2028IF099', 'Mahasiswa kelas lain', 90, 90, 90, 90, 90, 90, 90, 'A'])
post(f'/classes/{cl.pk}/aksi/', save(wb, 'E2-nilai-ekspor-siap.xlsx'), aksi='impor_nilai')

post(f'/classes/{cl.pk}/aksi/', aksi='rilis_nilai')
post(f'/classes/{cl.pk}/aksi/', aksi='hitung')
run = CalculationRun.objects.filter(class_ref=cl, status='Completed').latest('completed_at')
capaian = {a.target_ref.cpl.code: (round(float(a.value), 2), a.status)
           for a in Achievement.objects.filter(run=run, scope='Class').select_related('target_ref__cpl')}

# ---------------------------------------------------------------- F: workbook asesmen mini → konverter
wb = Workbook()
roster = [('24060129001', 'MAHASISWA CONTOH SATU'), ('24060129002', 'MAHASISWA CONTOH DUA'),
          ('24060129003', 'MAHASISWA CONTOH TIGA')]
summaries = {1: [('CPL-01', 'CTH101', 3)], 2: [('CPL-01', 'CTH102', 1), ('CPL-02', 'CTH102', 2)], 3: [], 4: []}
for semester, maps in summaries.items():
    ws = wb.active if semester == 1 else wb.create_sheet()
    ws.title = f'Mhs-Smt{semester}'
    ws.append(['', f'SEMESTER {semester}', '', 'CPL:', ''] + [cpl for cpl, _, _ in maps])
    ws.append(['', '', '', 'MK:', ''] + [mk for _, mk, _ in maps])
    ws.append(['', '', '', 'PAKET:', sum(w for *_, w in maps)] + [w for *_, w in maps])
    ws.append(['', '', '', 'MINIMAL:', ''])
    ws.append(['NO', 'NIM', 'NAMA', 'SMT', 'POIN'])
    if semester == 1:
        for i, (nim, name) in enumerate(roster, start=1):
            ws.append([i, nim, name, 1, None])
for sheet, code, name, semester, weights, marks in (
        ('CTH10129', 'CTH101', 'DASAR PEMROGRAMAN', 1, [('CPL-01', 3)], (85, 72, 58)),
        ('CTH10229', 'CTH102', 'BASIS DATA', 2, [('CPL-01', 1), ('CPL-02', 2)], (78, 66, 90))):
    ws = wb.create_sheet(sheet)
    head = [len(roster), '', code, name, 'Skor CPL:', '', 'Peserta :', 'Kelulusan CPL: ']
    vals = [29, '', '', '', None, '', len(roster), None]
    for cpl, w in weights:
        head.append(f'Bobot {cpl} :'); vals.append(w)
    ws.append(head); ws.append(vals)
    ws.append(['Ang', 'Kelas', 'NIM', 'Nama Mahasiswa', 'Semester', 'Status', 'Nilai Akhir Angka (0,00-100,00)',
               'Nilai Akhir Huruf (A/B/C/D/E)'])
    for (nim, student), mark in zip(roster, marks):
        ws.append([29, 'A', nim, student, semester, 'BARU', mark, 'A' if mark >= 80 else 'B' if mark >= 70 else 'C'])
data = save(wb, 'F-workbook-asesmen-mini.xlsx')
login('kaprodi')
response = client.post('/kurikulum/konversi-workbook/', {'program': 'PRG01',
                                                         'berkas': SimpleUploadedFile('w.xlsx', data)})
assert response.status_code == 200 and 'angkatan-2029' in response['Content-Disposition'], response.status_code
(OUT / 'F2-hasil-konversi-workbook.xlsx').write_bytes(response.content)
results.append(('konversi-workbook', '', True, ['F → F2 berhasil']))

print('\n'.join(f'{"OK " if ok else "GAGAL"} {url:32} {aksi:14} {" | ".join(m)[:160]}' for url, aksi, ok, m in results))
print('Capaian kelas:', capaian)
print('Berkas:', ', '.join(sorted(p.name for p in OUT.glob('*.xlsx'))))
