"""Tangkapan layar storyboard UC2 Mengelola RPS pada basis data CONTOH (kelas K66, dosen U02).

Pakai (dari folder obe-django):
    export DJANGO_SQLITE_PATH=/tmp/storyboard/storyboard.sqlite3        # alur utama + 4a + 5a
    .venv/bin/python <sumber>/capture_uc2.py utama
    export DJANGO_SQLITE_PATH=/tmp/storyboard/storyboard-uc2-4b.sqlite3 # salinan basis data segar, alternatif 4b
    .venv/bin/python <sumber>/capture_uc2.py 4b

Keluaran: /tmp/storyboard/shots/uc2-*.png, /tmp/storyboard/xlsx/uc2-*.xlsx, /tmp/storyboard/capture-uc2-<skenario>.json.
"""
import io
import json
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storyboard_kit import BASE, XLSX, client_for, log, sections, shoot  # noqa: E402

from django.core.files.uploadedfile import SimpleUploadedFile  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

from obe.models import Rps  # noqa: E402

MODE = sys.argv[1] if len(sys.argv) > 1 else 'utama'
K = '/classes/K66/'
dosen = client_for('dosen')


def upload(data, filename):
    return dosen.post(K + 'aksi/', {'aksi': 'impor_rps', 'berkas': SimpleUploadedFile(filename, data)}, follow=True)


def save(wb, name):
    path = XLSX / name
    wb.save(path)
    return path.read_bytes()


def cell(ws, section, index, column, value):
    rows = sections(ws)[section]
    cols = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6}
    ws.cell(row=rows[index], column=cols[column]).value = value  # value=None harus benar-benar mengosongkan sel
    return f'{rows[index]}:{column}'


if MODE == 'utama':
    # Layar 1. Perkuliahan, pilihan awal periode sekarang (2026/2027 GANJIL)
    shoot('uc2-sb01-perkuliahan', dosen.get('/classes/'),
          'Layar 1 · Halaman Perkuliahan (/classes/) · pilihan awal = periode sekarang (2026/2027 Ganjil) · '
          'Dosen Pengampu menekan menu Perkuliahan',
          [('<a class="nav-item active" href="/classes/"', '1.1', 'sb-in'),
           ('<form class="card period-filter"', '1a.1', 'sb-in')])
    # Layar 1a. Saring 2026/2027 GENAP, lalu pilih kelas K66
    shoot('uc2-sb01a-perkuliahan-genap', dosen.get('/classes/?tahun=2026/2027&semester=GENAP'),
          'Layar 1a · Halaman Perkuliahan disaring 2026/2027 Genap (alternatif 1a) · Dosen menekan kartu Kelas 2026-IF006-A',
          [('<a class="card classlink" href="/classes/K66/"', '2.1')])
    # Layar 2. Halaman Kelas (RPS versi 1 Draft dari data contoh)
    shoot('uc2-sb02-halaman-kelas', dosen.get(K),
          'Layar 2 · Halaman Kelas (/classes/K66/) · RPS versi 1 Draft · Dosen menekan Unduh template (RPS)',
          [('<a class="link-button" href="/classes/K66/template/rps/"', '3.1')], height=1500)
    # 5a. Ajukan versi 1 yang belum lengkap: asesmennya masih Draft, jadi jumlah bobot asesmen Published = 0
    shoot('uc2-sb05a-galat-ajukan', dosen.post(K + 'aksi/', {'aksi': 'ajukan_rps', 'rps_id': 'RPS66'}, follow=True),
          'Alternatif 5a · Ajukan versi 1 ditolak: RPS belum lengkap (jumlah bobot asesmen Published bukan 1) · status tetap Draft',
          [('<button class="primary" type="submit">Ajukan versi 1', '5a.1')])
    assert Rps.objects.get(pk='RPS66').status == 'Draft'

    # Layar 3. Berkas Template RPS dari aplikasi
    resp = dosen.get(K + 'template/rps/')
    assert resp.status_code == 200
    (XLSX / 'uc2-template-rps-K66.xlsx').write_bytes(resp.content)
    # Layar 3b. Berkas yang diisi dosen (di luar sistem)
    wb = load_workbook(io.BytesIO(resp.content))
    ws = wb['RPS_Kelas']
    marks = [cell(ws, 'RPS', 0, 'A', 'RPS Jaringan Komputer 2026/2027 GENAP (revisi)')]
    marks.append(cell(ws, 'Pertemuan', 7, 'B', 'Ujian Tengah Semester'))
    marks.append(cell(ws, 'Pertemuan', 7, 'C', 'Ujian tertulis'))
    marks.append(cell(ws, 'CPMK_CPL', 0, 'D', 'Analisis protokol menopang analisis kebutuhan jaringan'))
    marks.append(cell(ws, 'Asesmen', 2, 'F', datetime(2027, 6, 25, 9, 0)))
    good = save(wb, 'uc2-D-rps-K66-terisi.xlsx')
    (BASE / 'uc2-marks-terisi.json').write_text(json.dumps(marks), encoding='utf-8')

    # Layar 4. Form Unggah RPS
    shoot('uc2-sb04-form-unggah-rps', dosen.get(K),
          'Layar 4 · Form Unggah RPS di Halaman Kelas · Dosen memilih berkas uc2-D-rps-K66-terisi.xlsx, lalu menekan Unggah RPS',
          [('<form class="grow" method="post" action="/classes/K66/aksi/" enctype', '4.2', 'sb-bl'),
           ('<button class="primary" type="submit">Unggah RPS', '4.2')])
    # 4a. Galat isi: kode CPL di luar Daftar_CPL, bobot asesmen 0,9, materi minggu 16 kosong
    bad = load_workbook(io.BytesIO(good))
    wsb = bad['RPS_Kelas']
    cell(wsb, 'CPMK_CPL', 0, 'B', 'CPL-99')
    cell(wsb, 'Asesmen', 0, 'D', 0.1)
    cell(wsb, 'Pertemuan', 15, 'B', None)
    shoot('uc2-sb04a-galat-isi', upload(save(bad, 'uc2-contoh-galat-rps.xlsx'), 'uc2-contoh-galat-rps.xlsx'),
          'Alternatif 4a · Isi berkas salah: seluruh berkas ditolak, tidak ada yang disimpan · Dosen memperbaiki berkas lalu kembali ke Layar 4',
          height=1100)
    assert not Rps.objects.filter(class_ref_id='K66', version=2).exists()
    # Layar 5. Unggah berhasil → Draft, lalu tekan Ajukan
    shoot('uc2-sb05-rps-draft', upload(good, 'uc2-D-rps-K66-terisi.xlsx'),
          'Layar 5 · RPS versi 2 tersimpan sebagai Draft · Dosen memeriksa isinya, lalu menekan Ajukan versi 2',
          [('<button class="primary" type="submit">Ajukan versi 2', '5.1')], height=1500)
    v2 = Rps.objects.get(class_ref_id='K66', version=2)
    # Layar 6. Ajukan → langsung Verified oleh Aplikasi Verifikator
    shoot('uc2-sb06-rps-terverifikasi', dosen.post(K + 'aksi/', {'aksi': 'ajukan_rps', 'rps_id': v2.pk}, follow=True),
          'Layar 6 · RPS versi 2 diajukan dan langsung Verified atas nama Aplikasi Verifikator (AR-33) · bagian Nilai terbuka',
          height=1500)
    v2.refresh_from_db()
    assert (v2.status, v2.verified_by_id) == ('Verified', 'SYS-VERIFIKATOR')

elif MODE == '4b':
    assert Rps.objects.filter(class_ref_id='K66').count() == 1, 'skenario 4b butuh basis data segar'
    shoot('uc2-sb04b1-tombol-susun', dosen.get(K),
          'Alternatif 4b · Dosen menekan Susun di browser di Halaman Kelas (cara lain selain Excel)',
          [('<a class="link-button" href="/classes/K66/rps/edit/"', '4b.1')])
    page = dosen.get(K + 'rps/edit/')
    shoot('uc2-sb04b2-form-susun-rps', page,
          'Alternatif 4b · Form Susun RPS (/classes/K66/rps/edit/), terisi dari RPS terbaru; pilihan CPL hanya dari pemetaan Kaprodi',
          [('<details class="card"><summary>CPL yang diizinkan', '4b.2', 'sb-in')], height=1000,
          fills=[('sb-in card"><summary>CPL yang diizinkan', 'sb-in card" open><summary>CPL yang diizinkan')])
    shoot('uc2-sb04b2b-simpan', page,
          'Alternatif 4b · bagian bawah Form Susun RPS: dosen mengubah isian lalu menekan Simpan sebagai Draft',
          [('<button class="primary" type="submit">Simpan sebagai Draft', '4b.3')], height=900,
          scroll_to='.flow-actions button.primary')

    def editor_data(response, **changes):
        def fmt(value):
            if value is None:
                return ''
            if isinstance(value, datetime):
                return value.strftime('%Y-%m-%dT%H:%M')
            if isinstance(value, Decimal):
                return format(value.normalize(), 'f')
            return str(value)
        form = response.context['form']
        data = {'judul': fmt(form.initial['judul']), 'base': form.initial['base']}
        for group in response.context['groups']:
            fs = group['forms']
            rows = [f for f in fs if f.initial]
            data[f'{fs.prefix}-TOTAL_FORMS'] = str(len(rows))
            data[f'{fs.prefix}-INITIAL_FORMS'] = str(len(rows))
            data[f'{fs.prefix}-MIN_NUM_FORMS'] = '0'
            data[f'{fs.prefix}-MAX_NUM_FORMS'] = '100'
            for row in rows:
                for name in row.fields:
                    if name != 'DELETE':
                        data[row.add_prefix(name)] = fmt(row.initial.get(name))
        data.update(changes)
        return data

    bad = dosen.post(K + 'rps/edit/', editor_data(dosen.get(K + 'rps/edit/'), **{'Asesmen-0-bobot': '0.1'}))
    shoot('uc2-sb04b3-galat-susun', bad,
          'Alternatif 4b (galat) · Jumlah bobot asesmen 0,9: Form Susun RPS ditampilkan ulang dengan pesan galat dan isian terakhir',
          height=900)
    assert Rps.objects.filter(class_ref_id='K66').count() == 1
    ok = dosen.post(K + 'rps/edit/', editor_data(dosen.get(K + 'rps/edit/'),
                                                 **{'CPMK-0-pernyataan': 'Menganalisis protokol Jaringan Komputer'}), follow=True)
    shoot('uc2-sb04b4-susun-tersimpan', ok,
          'Alternatif 4b · RPS versi 2 tersimpan sebagai Draft lewat Form Susun RPS · lanjut ke langkah 5 (Ajukan)',
          [('<button class="primary" type="submit">Ajukan versi 2', '5.1')], height=1100)
    assert Rps.objects.get(class_ref_id='K66', version=2).status == 'Draft'

(BASE / f'capture-uc2-{MODE}.json').write_text(json.dumps({'layar': log}, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(log, ensure_ascii=False, indent=1))
