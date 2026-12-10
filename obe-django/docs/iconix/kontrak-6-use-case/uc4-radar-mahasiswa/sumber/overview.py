"""Gambar ringkasan storyboard UC1: miniatur setiap layar + panah ke layar berikutnya."""
import html
import subprocess
from pathlib import Path

SHOTS = Path('/tmp/storyboard/shots')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CW, CH, TH = 330, 262, 186  # lebar kartu, tinggi kartu, tinggi miniatur

cards = {  # id: (x, y, berkas, judul, keterangan tombol)
    'L1': (30, 110, 'sb01-beranda.png', 'Layar 1 · Halaman Beranda', '1.1 tekan Kurikulum'),
    'L2': (400, 110, 'sb02-daftar-kurikulum.png', 'Layar 2 · Halaman Daftar Kurikulum', '2.1 tekan Unduh template'),
    'L3': (770, 110, 'sb03-berkas-template.png', 'Layar 3 · Berkas Template Kurikulum', '2.2–2.3 berkas .xlsx diunduh'),
    'L3b': (1140, 110, 'sb03b-berkas-terisi.png', 'Layar 3b · Berkas terisi (di luar sistem)', '3.1 isi kerangka, target, angkatan'),
    'L4': (1140, 440, 'sb04-form-unggah.png', 'Layar 4 · Form Unggah Kurikulum', '3.2 pilih berkas, tekan Periksa'),
    'L5': (770, 440, 'sb05-periksa-lolos.png', 'Layar 5 · Pesan: Periksa lolos', '5.1 pilih berkas lagi, tekan Impor'),
    'L6': (400, 440, 'sb06-detail-kurikulum.png', 'Layar 6 · Halaman Detail Kurikulum', '5.2 / 6.1 Impor berhasil'),
    'A4a': (30, 800, 'sb04a-galat-isi.png', '4a · Galat isi berkas', '4a.3 perbaiki → kembali ke Layar 4'),
    'A4a2': (400, 800, 'sb04a2-galat-angkatan.png', '4a · Angkatan punya riwayat', '4a.3 perbaiki → kembali ke Layar 4'),
    'A4b': (770, 800, 'sb04b-versi-ganda.png', '4b · Versi sudah dipakai', '4b.3 naikkan versi → Layar 4'),
    'A4c': (1140, 800, 'sb04c-peringatan.png', '4c · Peringatan CPL tanpa pemetaan', 'tetap lolos → lanjut ke Layar 5'),
    'A6a1': (30, 1160, 'sb06a1-detail-tombol-edit-target.png', '6a · Detail: tekan Edit target', '6a.1 tekan Edit target'),
    'A6a2': (400, 1160, 'sb06a2-form-edit-target.png', '6a · Form Edit Target', '6a.3 ubah nilai, isi alasan, Simpan'),
    'A6a4': (770, 1160, 'sb06a4-target-diperbarui.png', '6a · Target diperbarui', '6a.6 kembali ke Layar 6'),
    'A6a3': (1140, 1160, 'sb06a3-galat-alasan.png', '6a · Galat (alasan kosong)', '6a.7 form ditampilkan ulang'),
    'A6b1': (30, 1520, 'sb06b1-form-tautkan-angkatan.png', '6b · Form Tautkan Angkatan', '6b.1 isi tahun, tekan Tautkan'),
    'A6b2': (400, 1520, 'sb06b2-angkatan-tertaut.png', '6b · Angkatan tertaut', '6b.5 pesan berhasil'),
    'A6b3': (770, 1520, 'sb06b3-galat-angkatan.png', '6b · Galat (punya riwayat)', '6b.5 pesan galat'),
}
sections = [(30, 92, 'Alur utama (Periksa lalu Impor)'), (30, 782, 'Alternatif 4a, 4b, 4c (dari Layar 4, sesudah Periksa/Impor)'),
            (30, 1142, 'Alternatif 6a: Edit target (dari Layar 6)'), (30, 1502, 'Alternatif 6b: Tautkan angkatan (dari Layar 6)')]


def mid(c, side):
    x, y = cards[c][0], cards[c][1]
    return {'r': (x + CW, y + CH / 2), 'l': (x, y + CH / 2), 'b': (x + CW / 2, y + CH), 't': (x + CW / 2, y)}[side]


arrows = [('L1', 'r', 'L2', 'l', ''), ('L2', 'r', 'L3', 'l', ''), ('L3', 'r', 'L3b', 'l', ''), ('L3b', 'b', 'L4', 't', ''),
          ('L4', 'l', 'L5', 'r', ''), ('L5', 'l', 'L6', 'r', ''),
          ('A6a1', 'r', 'A6a2', 'l', ''), ('A6a2', 'r', 'A6a4', 'l', ''),
          ('A6b1', 'r', 'A6b2', 'l', '')]
curved = [('A6a2', 'A6a3', 'galat'), ('A6b1', 'A6b3', 'galat')]

W, H = 1500, 1830
svg = [f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0" xmlns="http://www.w3.org/2000/svg">'
       '<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="10" markerHeight="10" orient="auto">'
       '<path d="M0,0 L10,5 L0,10 Z" fill="#111"/></marker></defs>']
for a, sa, b, sb, label in arrows:
    (x1, y1), (x2, y2) = mid(a, sa), mid(b, sb)
    dx = 6 if x2 > x1 else -6 if x2 < x1 else 0
    dy = 6 if y2 > y1 else 0
    svg.append(f'<line x1="{x1 + dx}" y1="{y1 + dy}" x2="{x2 - dx}" y2="{y2 - dy}" stroke="#111" stroke-width="3" marker-end="url(#a)"/>')
    if label:
        svg.append(f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 - 8}" font-size="13" font-family="Arial" text-anchor="middle" '
                   f'font-weight="bold">{label}</text>')
for a, b, label in curved:
    x1, y1 = cards[a][0] + CW / 2, cards[a][1]
    x2, y2 = cards[b][0] + CW / 2, cards[b][1]
    svg.append(f'<path d="M{x1},{y1 - 4} C{x1},{y1 - 40} {x2},{y2 - 40} {x2},{y2 - 6}" fill="none" stroke="#111" '
               f'stroke-width="2.5" stroke-dasharray="7 5" marker-end="url(#a)"/>')
    svg.append(f'<text x="{(x1 + x2) / 2}" y="{y1 - 34}" font-size="13" font-family="Arial" text-anchor="middle" font-weight="bold">{label}</text>')
svg.append('</svg>')

parts = []
for key, (x, y, fn, title, cap) in cards.items():
    parts.append(f'<div class="card" style="left:{x}px;top:{y}px"><div class="t">{html.escape(title)}</div>'
                 f'<div class="img" style="background-image:url(\'{(SHOTS / fn).as_uri()}\')"></div>'
                 f'<div class="c">{html.escape(cap)}</div></div>')
for x, y, text in sections:
    parts.append(f'<div class="sec" style="left:{x}px;top:{y - 26}px">{html.escape(text)}</div>')
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:{W}px;height:{H}px;position:relative;background:#fff;font-family:Arial,Helvetica,sans-serif;color:#111}}
h1{{position:absolute;left:30px;top:6px;margin:0;font-size:22px}} .sub{{position:absolute;left:30px;top:38px;font-size:13px}}
.card{{position:absolute;width:{CW - 4}px;height:{CH - 4}px;border:2px solid #111;background:#fff;box-sizing:content-box}}
.t{{font-size:13px;font-weight:bold;padding:5px 8px;border-bottom:1px solid #111;white-space:nowrap;overflow:hidden}}
.img{{height:{TH}px;background-size:cover;background-position:top left;border-bottom:1px solid #111}}
.c{{font-size:12.5px;padding:6px 8px}}
.sec{{position:absolute;font-size:15px;font-weight:bold;border-bottom:2px solid #111;padding-bottom:2px}}
</style></head><body><h1>GUI storyboard UC1 Mengelola Kurikulum — alur layar Kaprodi</h1>
<div class="sub">Angka pada keterangan = nomor kalimat teks use case. Gambar penuh setiap layar ada di storyboard.md. Tangkapan layar dari basis data contoh (bukan data nyata).</div>
{''.join(svg)}{''.join(parts)}</body></html>"""
out_html = Path('/tmp/storyboard/render/storyboard-00-alur.html')
out_html.parent.mkdir(parents=True, exist_ok=True)
out_html.write_text(page, encoding='utf-8')
png = Path('/tmp/storyboard/shots/storyboard-00-alur.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
                '--disable-extensions', '--user-data-dir=/tmp/storyboard/chrome-prof', '--allow-file-access-from-files',
                '--force-device-scale-factor=1.5', f'--screenshot={png}', f'--window-size={W},{H}', out_html.as_uri()],
               check=True, capture_output=True, timeout=120)
print(png)

# Salin semua gambar ke folder UC1 dengan nama storyboard-*.png
import shutil, sys  # noqa: E401,E402
DEST = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
for src in sorted(SHOTS.glob('sb*.png')):
    shutil.copyfile(src, DEST / ('storyboard-' + src.name[2:]))
shutil.copyfile(png, DEST / png.name)
print('disalin ke', DEST)
