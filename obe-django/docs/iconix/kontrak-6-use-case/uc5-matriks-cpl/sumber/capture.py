"""Room 1: tangkapan layar storyboard UC1 pada basis data CONTOH (/tmp/room3/storyboard.sqlite3).

Pakai:
    cd /Users/zoemohamed/project/research-system/obe-django
    export DJANGO_SQLITE_PATH=/tmp/room3/storyboard.sqlite3
    .venv/bin/python /tmp/room3/capture.py

Tidak menyentuh db.sqlite3 dan tidak menulis ke uat/. Keluaran: /tmp/room3/html, /tmp/room3/xlsx, /tmp/room3/shots.
Logika akun demo dan isi KUR-UAT disalin dari uat/buat_template_contoh.py (bagian Kaprodi saja).
"""
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path('/Users/zoemohamed/project/research-system/obe-django')
BASE = Path('/tmp/room3').resolve()
HTML, XLSX, SHOTS = BASE / 'html', BASE / 'xlsx', BASE / 'shots'
for d in (HTML, XLSX, SHOTS):
    d.mkdir(parents=True, exist_ok=True)

db = Path(os.environ.get('DJANGO_SQLITE_PATH', '')).resolve()
if not str(db).startswith(str(BASE)):
    sys.exit(f'Tolak: DJANGO_SQLITE_PATH harus di {BASE}, sekarang "{db}".')

sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django  # noqa: E402
django.setup()
from django.conf import settings  # noqa: E402
assert Path(settings.DATABASES['default']['NAME']).resolve() == db, 'basis data bukan basis data contoh'

from django.contrib.auth import get_user_model  # noqa: E402
from django.core.files.uploadedfile import SimpleUploadedFile  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.utils import setup_test_environment  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

from obe.models import Curriculum, LoginProfile  # noqa: E402

setup_test_environment()
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CSS = (ROOT / 'static' / 'obe' / 'app.css').read_text(encoding='utf-8')
EXTRA_CSS = """
.sb-hit{position:relative;outline:4px solid #e4002b !important;outline-offset:4px;border-radius:8px}
.sb-hit::after{content:attr(data-sb);position:absolute;top:-17px;right:-17px;z-index:9;background:#e4002b;color:#fff;
 border-radius:15px;min-width:16px;height:30px;padding:0 8px;font:700 15px/30px Arial,Helvetica,sans-serif;text-align:center;
 white-space:nowrap;outline:none}
.sb-hit.sb-in::after{top:10px;right:12px}
.sb-hit.sb-bl::after{top:auto;bottom:-17px;right:auto;left:-17px}
.sb-caption{position:fixed;left:0;right:0;bottom:0;z-index:99;background:#111;color:#fff;
 font:600 15px/1.35 Arial,Helvetica,sans-serif;padding:9px 18px}
"""

# Akun demo tanpa password, hanya di basis data contoh (masuk lewat force_login).
for username, domain in [('kaprodi', 'U01'), ('dosen', 'U02'), ('gpm', 'U03'), ('wali', 'U04'), ('mahasiswa', 'US001')]:
    account, _ = get_user_model().objects.get_or_create(username=username)
    LoginProfile.objects.get_or_create(user=account, defaults={'domain_user_id': domain})
client = Client()
client.force_login(get_user_model().objects.get(username='kaprodi'))
log = []


def standalone(html, caption, hits, fills=()):
    """HTML halaman → berkas mandiri: CSS inline, tanpa font luar, dengan penanda tombol yang ditekan."""
    html = re.sub(r'<link[^>]+(fonts\.googleapis|fonts\.gstatic)[^>]*>', '', html)
    html = re.sub(r'<link rel="stylesheet" href="/static/obe/app\.css[^"]*">', f'<style>{CSS}{EXTRA_CSS}</style>', html)
    for hit in hits:
        needle, badge = hit[0], hit[1]
        extra = hit[2] if len(hit) > 2 else ''
        if needle not in html:
            raise SystemExit(f'Penanda tidak ditemukan: {needle!r}')
        tag_end = html.index('>', html.index(needle))
        opening = html[html.index(needle):tag_end]
        if 'class="' in opening:
            marked = opening.replace('class="', f'data-sb="{badge}" class="sb-hit {extra} ', 1)
        else:
            marked = opening + f' data-sb="{badge}" class="sb-hit {extra}"'
        html = html.replace(opening, marked, 1)
    for old, new in fills:  # isian yang diketik aktor (hanya tampilan storyboard)
        if old not in html:
            raise SystemExit(f'Isian tidak ditemukan: {old!r}')
        html = html.replace(old, new, 1)
    if caption:
        html = html.replace('</body>', f'<div class="sb-caption">{caption}</div></body>')
    return html


def shoot(name, response, caption='', hits=(), height=900, fills=()):
    assert response.status_code == 200, (name, response.status_code)
    page = HTML / f'{name}.html'
    page.write_text(standalone(response.content.decode('utf-8'), caption, hits, fills), encoding='utf-8')
    png = SHOTS / f'{name}.png'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                    '--no-default-browser-check', '--disable-extensions', f'--user-data-dir={BASE / "chrome-prof"}',
                    f'--screenshot={png}', f'--window-size=1400,{height}', page.as_uri()],
                   check=True, capture_output=True, timeout=90)
    messages = [str(m) for m in response.context['messages']] if response.context and 'messages' in response.context else []
    log.append({'layar': name, 'url': response.request.get('PATH_INFO'), 'pesan': messages})
    return response


def fill(ws, rows):
    if ws.max_row > 1:
        ws.delete_rows(2, ws.max_row)
    for row in rows:
        ws.append(row)


def to_bytes(wb, name):
    path = XLSX / name
    wb.save(path)
    return path.read_bytes()


def upload(aksi, data, filename='A-kerangka-kurikulum.xlsx'):
    return client.post('/kurikulum/impor/', {'aksi': aksi, 'program': 'PRG01',
                                             'berkas': SimpleUploadedFile(filename, data)}, follow=True)


# 1. Beranda → menu Kurikulum
shoot('sb01-beranda', client.get('/'),
      'Layar 1 · Halaman Beranda (/) · Kaprodi menekan Kurikulum',
      [('<a class="card classlink" href="/kurikulum/"', '1.1', 'sb-in')])

# 2. Daftar kurikulum → Unduh template
shoot('sb02-daftar-kurikulum', client.get('/kurikulum/'),
      'Layar 2 · Halaman Daftar Kurikulum (/kurikulum/) · Kaprodi menekan Unduh template',
      [('<a class="link-button" href="/kurikulum/template/kerangka/"', '2.1')])

# 3. Berkas template dari aplikasi, lalu diisi seperti uat/template-contoh/A (KUR-UAT)
resp = client.get('/kurikulum/template/kerangka/')
assert resp.status_code == 200
template_bytes = resp.content
(XLSX / 'template-kerangka-kurikulum.xlsx').write_bytes(template_bytes)
wb = load_workbook(io.BytesIO(template_bytes))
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
good = to_bytes(wb, 'A-kerangka-kurikulum.xlsx')

# 4. Form Unggah → Periksa (layar sebelum tombol ditekan = daftar kurikulum dengan form ditandai)
shoot('sb04-form-unggah', client.get('/kurikulum/'),
      'Layar 4 · Form Unggah Kurikulum · Kaprodi memilih program studi dan berkas A-kerangka-kurikulum.xlsx, lalu menekan Periksa',
      [('<form class="grow" method="post" action="/kurikulum/impor/"', '3.2', 'sb-bl'),
       ('<button type="submit" name="aksi" value="periksa"', '3.2')])

# 4 (hasil) → Periksa lolos; layar 5 = tombol Impor ditekan
shoot('sb05-periksa-lolos', upload('periksa', good),
      'Layar 5 · Pesan Hasil Periksa/Impor: Periksa lolos, belum ada yang disimpan · Kaprodi memilih berkas yang sama lalu menekan Impor',
      [('<button class="primary" type="submit" name="aksi" value="impor"', '5.1')])

# 4a. galat isi: kontribusi 0, alasan kosong, semester 9, kode CPL tak dikenal di Target
bad = load_workbook(io.BytesIO(good))
fill(bad['Kurikulum'], [['KUR-UAT', 1, 144, '20x8']])
fill(bad['MataKuliah'], [['IF001', 'Pemrograman', 3, 1], ['UAT201', 'Uji Analisis Sistem', 3, 9],
                         ['UAT202', 'Uji Proyek Perangkat Lunak', 4, 5]])
fill(bad['Pemetaan_CPL'], [['IF001', 'CPL-02', 0.1, 'Latihan membangun program'],
                           ['UAT201', 'CPL-01', 1.5, 'Analisis kebutuhan adalah inti mata kuliah'],
                           ['UAT202', 'CPL-02', 0.2, None]])
fill(bad['Target'], [['CPL-01', '2026/2027 GANJIL', 70, 75], ['CPL-09', '2026/2027 GANJIL', 65, 80]])
shoot('sb04a-galat-isi', upload('periksa', to_bytes(bad, 'contoh-galat-isi.xlsx'), 'contoh-galat-isi.xlsx'),
      'Alternatif 4a · Ada isian salah: seluruh berkas ditolak, pesan galat menyebut sheet dan baris · Kaprodi memperbaiki lalu kembali ke Periksa')

# 4c. peringatan CPL tanpa pemetaan
warn = load_workbook(io.BytesIO(good))
fill(warn['CPL'], [['CPL-01', 'Menganalisis kebutuhan dan data'],
                   ['CPL-02', 'Merancang dan membangun solusi perangkat lunak'],
                   ['CPL-03', 'Berkomunikasi secara efektif']])
shoot('sb04c-peringatan', upload('periksa', to_bytes(warn, 'contoh-cpl-tanpa-pemetaan.xlsx'), 'contoh-cpl-tanpa-pemetaan.xlsx'),
      'Alternatif 4c · CPL-03 belum punya baris Pemetaan_CPL: Periksa tetap lolos dengan peringatan')

# 5 → 6. Impor → Detail kurikulum
resp = upload('impor', good)
cur = Curriculum.objects.get(code='KUR-UAT', version=1)
shoot('sb06-detail-kurikulum', resp,
      'Layar 6 · Halaman Detail Kurikulum (/kurikulum/&lt;id&gt;/) · Pesan Hasil Periksa/Impor: Impor berhasil, status Approved',
      height=2600)

# 4b. versi ganda (impor ulang berkas yang sama)
shoot('sb04b-versi-ganda', upload('impor', good),
      'Alternatif 4b · Kode KUR-UAT versi 1 sudah ada: berkas ditolak, versi harus dinaikkan')

# 6a. Edit target
detail = client.get(f'/kurikulum/{cur.pk}/')
shoot('sb06a1-detail-tombol-edit-target', detail,
      'Alternatif 6a · Kaprodi menekan Edit target di Halaman Detail Kurikulum',
      [(f'<a class="link-button" href="/kurikulum/{cur.pk}/target/edit/"', '6a.1')], height=2600)
form = client.get(f'/kurikulum/{cur.pk}/target/edit/')
t0 = list(form.context['targets'])[0]
shoot('sb06a2-form-edit-target', form,
      'Alternatif 6a · Form Edit Target: ubah ambang atau target, isi alasan, lalu tekan Simpan perubahan',
      [('<button class="primary" type="submit">Simpan perubahan', '6a.3')],
      fills=[(f'name="ambang_{t0.pk}" value="70"', f'name="ambang_{t0.pk}" value="72"'),
             ('name="alasan" value=""', 'name="alasan" value="Keputusan rapat prodi (contoh)"')])
targets = list(form.context['targets'])
data = {'alasan': ''}
for t in targets:
    data[f'ambang_{t.pk}'] = str(t.threshold)
    data[f'target_{t.pk}'] = str(t.target_percent)
first = targets[0]
data[f'ambang_{first.pk}'] = '72'
shoot('sb06a3-galat-alasan', client.post(f'/kurikulum/{cur.pk}/target/edit/', data, follow=True),
      'Alternatif 6a (galat) · Alasan kosong: Form Edit Target ditampilkan ulang dengan pesan galat')
data['alasan'] = 'Keputusan rapat prodi (contoh)'
shoot('sb06a4-target-diperbarui', client.post(f'/kurikulum/{cur.pk}/target/edit/', data, follow=True),
      'Alternatif 6a · Target tersimpan; Halaman Detail Kurikulum menampilkan pesan berhasil (lihat tabel Ambang dan target CPL)', height=2600)

# 6b. Tautkan angkatan
shoot('sb06b1-form-tautkan-angkatan', client.get(f'/kurikulum/{cur.pk}/'),
      'Alternatif 6b · Form Tautkan Angkatan (menambah angkatan setelah impor): isi tahun masuk lalu tekan Tautkan angkatan',
      [(f'<form method="post" action="/kurikulum/{cur.pk}/angkatan/"', '6b.1')],
      fills=[('placeholder="Contoh: 2027"', 'placeholder="Contoh: 2027" value="2029"')])
shoot('sb06b2-angkatan-tertaut', client.post(f'/kurikulum/{cur.pk}/angkatan/', {'entry_year': 2029}, follow=True),
      'Alternatif 6b · Angkatan 2029 ikut tertaut ke KUR-UAT versi 1 (angkatan 2028 sudah tertaut saat Impor)')
shoot('sb06b3-galat-angkatan', client.post(f'/kurikulum/{cur.pk}/angkatan/', {'entry_year': 2020}, follow=True),
      'Alternatif 6b (galat) · Angkatan 2020 sudah punya mahasiswa dan kelas: kurikulumnya tidak dipindahkan')

# 4a (angkatan): angkatan di kolom Excel sudah punya riwayat akademik di kurikulum lain → seluruh berkas ditolak
late = load_workbook(io.BytesIO(good))
fill(late['Kurikulum'], [['KUR-UAT', 2, 144, 2020]])
shoot('sb04a2-galat-angkatan', upload('periksa', to_bytes(late, 'contoh-angkatan-berriwayat.xlsx'), 'contoh-angkatan-berriwayat.xlsx'),
      'Alternatif 4a · Angkatan 2020 di kolom angkatan sudah punya mahasiswa dan kelas di kurikulum lain: seluruh berkas ditolak')

(BASE / 'capture-log.json').write_text(json.dumps({'curriculum_id': cur.pk, 'layar': log}, ensure_ascii=False, indent=1),
                                      encoding='utf-8')
print(json.dumps({'curriculum_id': cur.pk, 'layar': log}, ensure_ascii=False, indent=1))
