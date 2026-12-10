"""Tangkapan layar storyboard UC3 Mengelola Nilai pada basis data CONTOH (kelas K66, dosen U02).

Prasyarat: K66 sudah punya RPS Verified (jalankan dulu capture_uc2.py utama pada basis data yang sama),
lalu salin basis data itu untuk skenario alternatif. Dari folder obe-django:
    export DJANGO_SQLITE_PATH=/tmp/storyboard/storyboard.sqlite3        ; .venv/bin/python <sumber>/capture_uc3.py utama
    export DJANGO_SQLITE_PATH=/tmp/storyboard/storyboard-uc3-alt.sqlite3 ; .venv/bin/python <sumber>/capture_uc3.py alt   # 2d lalu 2a
    export DJANGO_SQLITE_PATH=/tmp/storyboard/storyboard-uc3-4a.sqlite3  ; .venv/bin/python <sumber>/capture_uc3.py 4a
"""
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storyboard_kit import BASE, XLSX, client_for, log, shoot  # noqa: E402

from django.core.files.uploadedfile import SimpleUploadedFile  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402

from obe.models import CalculationRun, Enrollment, Rps, Score  # noqa: E402

MODE = sys.argv[1] if len(sys.argv) > 1 else 'utama'
K = '/classes/K66/'
dosen = client_for('dosen')
assert Rps.objects.filter(class_ref_id='K66', status='Verified').exists(), 'jalankan capture_uc2.py utama lebih dulu'
# Nilai contoh (A1 Tugas, A2 UTS, A3 Proyek/UAS); 2026IF001 sama dengan contoh kontrak §7 (94, 92, 90).
VALUES = {'2026IF001': (94, 92, 90), '2026IF002': (85, 80, 78), '2026IF003': (60, 55, 50), '2026IF004': (72, 70, 66),
          '2026IF005': (88, 84, 81), '2026IF006': (78, 75, 74), '2026IF007': (50, 45, 40), '2026IF008': (90, 86, 85),
          '2026IF009': (70, 72, 71), '2026IF010': (65, 58, 62)}
CODES = ('A1', 'A2', 'A3')


def upload(data, filename):
    return dosen.post(K + 'aksi/', {'aksi': 'impor_nilai', 'berkas': SimpleUploadedFile(filename, data)}, follow=True)


def save(wb, name):
    path = XLSX / name
    wb.save(path)
    return path.read_bytes()


def template():
    resp = dosen.get(K + 'template/nilai/')
    assert resp.status_code == 200, resp.status_code
    return resp.content


def fill(data, only=CODES):
    wb = load_workbook(io.BytesIO(data))
    ws = wb['Nilai']
    head = next(r for r in range(1, 15) if ws.cell(row=r, column=1).value == 'nim')
    for r in range(head + 1, ws.max_row + 1):
        nim, code = ws.cell(row=r, column=1).value, ws.cell(row=r, column=3).value
        if code in only:
            ws.cell(row=r, column=6).value = VALUES[nim][CODES.index(code)]
    return wb, head


if MODE == 'utama':
    shoot('uc3-sb01-halaman-kelas', dosen.get(K),
          'Layar 1 · Halaman Kelas (/classes/K66/) · RPS versi 2 Verified · Dosen menekan Unduh template (Nilai)',
          [('<a class="link-button" href="/classes/K66/template/nilai/"', '1.1')], height=1000)
    raw = template()
    (XLSX / 'uc3-template-nilai-K66.xlsx').write_bytes(raw)
    wb, head = fill(raw)
    good = save(wb, 'uc3-E1-nilai-K66-terisi.xlsx')
    (BASE / 'uc3-head.json').write_text(json.dumps({'head': head}), encoding='utf-8')
    shoot('uc3-sb02-form-unggah-nilai', dosen.get(K),
          'Layar 2 · Form Unggah Nilai di Halaman Kelas · Dosen memilih berkas uc3-E1-nilai-K66-terisi.xlsx, lalu menekan Unggah nilai',
          [('<input type="file" name="berkas" accept=".xlsx" required aria-label="Berkas nilai', '2.2', 'sb-bl'),
           ('<button class="primary" type="submit">Unggah nilai', '2.2')], height=1000)
    # 2c. galat: nilai 150 (> skor_maks), kode asesmen tidak dikenal
    bad, _ = fill(raw)
    ws = bad['Nilai']
    ws.cell(row=head + 1, column=6).value = 150
    ws.cell(row=head + 2, column=3).value = 'A9'
    shoot('uc3-sb02c-galat-isi', upload(save(bad, 'uc3-contoh-galat-nilai.xlsx'), 'uc3-contoh-galat-nilai.xlsx'),
          'Alternatif 2c · Isi berkas salah: seluruh berkas ditolak, tidak ada nilai yang disimpan · Dosen memperbaiki lalu kembali ke Layar 2',
          height=1000)
    assert not Score.objects.filter(enrollment__class_ref_id='K66').exists()
    shoot('uc3-sb03-nilai-draft', upload(good, 'uc3-E1-nilai-K66-terisi.xlsx'),
          'Layar 3 · 30 nilai tersimpan sebagai Draft (oranye di tabel Nilai mahasiswa) · Dosen menekan Rilis 30 nilai Draft',
          [('<button class="primary" type="submit">Rilis', '3.1')], height=1000)
    shoot('uc3-sb03b-tabel-draft', dosen.get(K),
          'Layar 3 (bawah) · tabel Nilai mahasiswa: nilai Draft ditandai oranye sebelum dirilis', [],
          height=900, scroll_to='.score-draft')
    shoot('uc3-sb04-nilai-dirilis', dosen.post(K + 'aksi/', {'aksi': 'rilis_nilai'}, follow=True),
          'Layar 4 · 30 nilai dirilis dan terkunci (Released) · Dosen menekan Hitung capaian',
          [('<button class="primary" type="submit">Hitung capaian', '4.1')], height=1000)
    assert Score.objects.filter(enrollment__class_ref_id='K66', status='Released').count() == 30
    shoot('uc3-sb05-hasil-perhitungan', dosen.post(K + 'aksi/', {'aksi': 'hitung'}, follow=True),
          'Layar 5 · Capaian kelas dihitung · bagian Hasil perhitungan: capaian kelas, target, jumlah yang mencapai ambang, status',
          [], height=1000, scroll_to='a[href^="/achievement/"]')
    shoot('uc3-sb05b-pesan-hitung', dosen.get(K),
          'Layar 5 (atas) · langkah 1–6 tercentang; bagian Hasil perhitungan ada di bawah', [], height=900)
    assert CalculationRun.objects.filter(class_ref_id='K66', status='Completed').exists()
    shoot('uc3-sb02b-sudah-released', upload(good, 'uc3-E1-nilai-K66-terisi.xlsx'),
          'Alternatif 2b · Unggah ulang setelah rilis: nilai Released tidak diubah', [], height=900)
    kaprodi = client_for('kaprodi')
    shoot('uc3-sb04b-kaprodi-ditolak', kaprodi.post(K + 'aksi/', {'aksi': 'hitung'}, follow=True),
          'Alternatif 4b · Kaprodi membuka Halaman Kelas: tidak ada tombol Hitung capaian; permintaan Hitung langsung ditolak server',
          [], height=1000)

elif MODE == 'alt':
    assert not Score.objects.filter(enrollment__class_ref_id='K66').exists(), 'skenario alt butuh K66 tanpa nilai'
    shoot('uc3-sb02d1-tombol-isi', dosen.get(K),
          'Alternatif 2d · Dosen menekan Isi per mahasiswa di Halaman Kelas',
          [('<a class="link-button" href="/classes/K66/nilai/edit/"', '2d.1')], height=900)
    en = Enrollment.objects.get(class_ref_id='K66', student__nim='2026IF002')
    url = f'{K}nilai/edit/?peserta={en.pk}'
    page = dosen.get(url)
    form = page.context['form']
    fills = [(f'name="score_{i}"', f'name="score_{i}" value="{v}"') for i, v in enumerate(VALUES['2026IF002'])]
    shoot('uc3-sb02d2-form-nilai', page,
          'Alternatif 2d · Form Nilai Mahasiswa (/classes/K66/nilai/edit/): pilih mahasiswa, isi skor per asesmen, tekan Simpan sebagai Draft',
          [('<form method="get" class="card"', '2d.3', 'sb-in'),
           ('<button class="primary" type="submit">Simpan sebagai Draft', '2d.3')], height=900, fills=fills)
    data = {'base': form.initial['base'], 'score_0': '150', 'score_1': '80', 'score_2': '78'}
    shoot('uc3-sb02d3-galat-form', dosen.post(url, data, follow=True),
          'Alternatif 2d (galat) · Skor 150 di luar 0–100: Form Nilai Mahasiswa ditampilkan ulang dengan pesan galat', [], height=900)
    data = {'base': form.initial['base'], **{f'score_{i}': str(v) for i, v in enumerate(VALUES['2026IF002'])}}
    shoot('uc3-sb02d4-tersimpan', dosen.post(url, data, follow=True),
          'Alternatif 2d · Nilai 2026IF002 tersimpan sebagai Draft; rilis tetap dari Halaman Kelas', [], height=900)
    assert Score.objects.filter(enrollment=en, status='Draft').count() == 3
    # 2a. Ekspor SIAP (bentuk ImporNilaiLuarTests): judul kolom dicocokkan ke nama/jenis asesmen
    wb = Workbook()
    ws = wb.active
    ws.title = 'Sheet1'
    ws.append(['Mata Kuliah', ': IF006 - Jaringan Komputer'])
    ws.append(['Tahun Ajaran', ': 2026/2027'])
    ws.append(['Semester', ': Genap'])
    ws.append([])
    ws.append(['No', 'NIM', 'Nama', 'Nilai Tugas', 'Nilai UTS', 'Nilai UAS', 'Nilai Akhir Angka', 'Nilai Akhir Huruf'])
    for i, (nim, (a, b, c)) in enumerate(list(VALUES.items()) + [('2099IF999', (70, 70, 70))], start=1):
        ws.append([i, nim, f'Mahasiswa {i}', a, b, c, round(0.2 * a + 0.2 * b + 0.6 * c, 2), 'B'])
    data = save(wb, 'uc3-E2-ekspor-siap-K66.xlsx')
    shoot('uc3-sb02a-ekspor-siap', upload(data, 'uc3-E2-ekspor-siap-K66.xlsx'),
          'Alternatif 2a · Berkas ekspor SIAP dikenali: kolom dicocokkan ke asesmen, NIM di luar kelas dilewati, nilai tersimpan Draft',
          [], height=900)

elif MODE == '4a':
    wb, _ = fill(template(), only=('A1',))
    upload(save(wb, 'uc3-nilai-hanya-A1.xlsx'), 'uc3-nilai-hanya-A1.xlsx')
    dosen.post(K + 'aksi/', {'aksi': 'rilis_nilai'})
    assert Score.objects.filter(enrollment__class_ref_id='K66', status='Released').count() == 10
    shoot('uc3-sb04a-galat-hitung', dosen.post(K + 'aksi/', {'aksi': 'hitung'}, follow=True),
          'Alternatif 4a · Baru nilai A1 yang dirilis: tidak ada mahasiswa dengan nilai lengkap, perhitungan dibatalkan',
          [], height=900)
    assert not CalculationRun.objects.filter(class_ref_id='K66').exists()

(BASE / f'capture-uc3-{MODE}.json').write_text(json.dumps({'layar': log}, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(log, ensure_ascii=False, indent=1))
