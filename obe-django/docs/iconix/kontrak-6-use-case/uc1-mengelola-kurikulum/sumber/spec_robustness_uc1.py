"""Robustness diagram UC1 Mengelola Kurikulum, dipecah menjadi 2 gambar (keputusan pengguna 11 Des 2026):
  - robustness-uc1-utama: alur utama + alternatif 4a, 4b, 4c (galat angkatan = 4d di README kontrak, di sini 4a.1)
  - robustness-uc1-alternatif-6a-6b: Edit target (6a) dan Tautkan angkatan (6b)
Saat dijalankan, skrip juga mengecek aturan ICONIX dan memastikan setiap kalimat use case muncul di salah satu gambar.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from iconix_draw import check_robustness, robustness  # noqa: E402
from uc1_text import ALL  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
OUT.mkdir(parents=True, exist_ok=True)


def N(kind, label, x, y, refs='', **kw):
    d = {'kind': kind, 'label': label, 'x': x, 'y': y, 'refs': refs}
    if kind == 'entity':
        d['lab'] = 'right'
    d.update(kw)
    return d


def E(a, b, label=None, **kw):
    d = {'a': a, 'b': b}
    if label:
        d['label'] = label
    d.update(kw)
    return d


LEGEND = [
    'Cara membaca: aktor hanya terhubung ke boundary; boundary ke control; control ke entity atau control lain.',
    'Angka kecil di bawah/di samping nama = nomor kalimat teks use case (teks-use-case.md) yang diwakili elemen itu.',
    'Label [..] pada panah = kondisi. Control bukan kelas; di sequence, control menjadi operasi.',
]

# ------------------------------------------------------------------ gambar 1: alur utama + 4a, 4b, 4c
BX, EX = 300, 1640
UTAMA_NODES = {
    'K': N('actor', 'Kaprodi', 80, 600),
    'B1': N('boundary', 'Halaman Beranda', BX, 110, '1.1'),
    'B2': N('boundary', 'Halaman Daftar\nKurikulum', BX, 270, '1.2 · 2.1'),
    'B3': N('boundary', 'Berkas Template\nKurikulum', BX, 440, '2.2 · 2.3 · 3.1'),
    'B4': N('boundary', 'Form Unggah\nKurikulum', BX, 610, '3.2 · 5.1 · 4a.3 · 4b.3'),
    'B5': N('boundary', 'Pesan Hasil\nPeriksa/Impor', BX, 800, '4.8 · 5.2 · 4a.2 · 4b.2 · 4c.2'),
    'B6': N('boundary', 'Halaman Detail\nKurikulum', BX, 1060, '6.1'),
    'C0': N('control', 'Tampilkan daftar\nkurikulum', 600, 170, '1.2'),
    'C1': N('control', 'Sediakan template', 600, 350, '2.2 · 2.3'),
    'C2': N('control', 'Baca berkas', 580, 610, '4.1 · 4a.1'),
    'C3': N('control', 'Periksa kerangka', 830, 560, '4.2 · 4.3 · 4a.1 · 4b.1 · 4b.2'),
    'C4': N('control', 'Periksa target', 1080, 640, '4.4 · 4a.1'),
    'C5': N('control', 'Simpan kurikulum', 1080, 800, '4.5 · 5.2'),
    'C11': N('control', 'Tautkan angkatan', 1330, 1300, '4.6 · 4a.1'),
    'C12': N('control', 'Cari CPL tanpa\npemetaan', 1080, 960, '4c.1'),
    'C6': N('control', 'Batalkan penyimpanan\n(Periksa)', 800, 990, '4.7'),
    'C7': N('control', 'Tampilkan\nringkasan/galat', 600, 800, '4.8 · 5.2 · 4a.2 · 4b.2 · 4c.2'),
    'C8': N('control', 'Tampilkan detail\nkurikulum', 1050, 1100, '6.1'),
    'Program': N('entity', 'Program', EX, 110, '1.2 · 3.2 · 4.3'),
    'Period': N('entity', 'Period', EX, 250, '2.3 · 4.4'),
    'FormulaPolicy': N('entity', 'FormulaPolicy', EX, 390, '4.4'),
    'Curriculum': N('entity', 'Curriculum', EX, 530, '1.2 · 4.5 · 4.6 · 4b.1 · 6.1'),
    'Course': N('entity', 'Course', EX, 670, '4.3 · 4.5 · 6.1'),
    'CurriculumCourse': N('entity', 'CurriculumCourse', EX, 810, '4.5 · 6.1'),
    'Cpl': N('entity', 'Cpl', EX, 950, '4.5 · 4c.1 · 6.1'),
    'CourseCplMap': N('entity', 'CourseCplMap', EX, 1090, '4.5 · 4c.1 · 6.1'),
    'OutcomeTarget': N('entity', 'OutcomeTarget', EX, 1230, '4.5 · 6.1'),
    'Cohort': N('entity', 'Cohort', EX, 1370, '4.6 · 6.1'),
}
UTAMA_EDGES = [E('K', b) for b in ('B1', 'B2', 'B3', 'B4', 'B5', 'B6')] + [
    E('B1', 'C0'), E('C0', 'B2'), E('C0', 'B4'), E('C0', 'Program'), E('C0', 'Curriculum'),
    E('B2', 'C1'), E('C1', 'Period'), E('C1', 'B3'),
    E('B4', 'C2'), E('C2', 'C3', '[terbaca]'), E('C2', 'C7', '[galat]'),
    E('C3', 'Program'), E('C3', 'Curriculum'), E('C3', 'Course'), E('C3', 'C4', '[lolos]'), E('C3', 'C7', '[galat]'),
    E('C4', 'Period'), E('C4', 'FormulaPolicy'), E('C4', 'C5', '[lolos]'), E('C4', 'C7', '[galat]'),
    E('C5', 'Curriculum'), E('C5', 'Course'), E('C5', 'CurriculumCourse'), E('C5', 'Cpl'), E('C5', 'CourseCplMap'),
    E('C5', 'OutcomeTarget'), E('C5', 'C11', '[ada angkatan]'), E('C5', 'C12'), E('C5', 'C7', '[galat]'),
    E('C11', 'Cohort'), E('C11', 'Curriculum'),
    E('C12', 'Cpl'), E('C12', 'CourseCplMap'), E('C12', 'C6', '[Periksa]'), E('C12', 'C7', '[Impor]'),
    E('C6', 'C7'), E('C7', 'B5'), E('C7', 'C8', '[Impor]'),
    E('C8', 'Curriculum'), E('C8', 'Course'), E('C8', 'CurriculumCourse'), E('C8', 'Cpl'), E('C8', 'CourseCplMap'),
    E('C8', 'OutcomeTarget'), E('C8', 'Cohort'), E('C8', 'B6'),
]
SPEC_UTAMA = {
    'title': 'Robustness diagram UC1 Mengelola Kurikulum — alur utama + alternatif 4a, 4b, 4c',
    'subtitle': 'Periksa lalu Impor, termasuk penautan angkatan dari kolom Excel (4.6). Galat angkatan masuk 4a.1 '
                '(README kontrak: 4d). Hitam putih.',
    'w': 1860, 'h': 1500, 'nodes': UTAMA_NODES, 'edges': UTAMA_EDGES, 'legend': LEGEND, 'legend_xy': (24, 1442),
}

# ------------------------------------------------------------------ gambar 2: alternatif 6a dan 6b
AX, AE = 300, 1220
ALT_NODES = {
    'K': N('actor', 'Kaprodi', 80, 420),
    'B6': N('boundary', 'Halaman Detail\nKurikulum', AX, 200, '6a.1 · 6a.6 · 6b.5'),
    'B7': N('boundary', 'Form Edit Target', AX, 430, '6a.2 · 6a.3 · 6a.7'),
    'B8': N('boundary', 'Form Tautkan\nAngkatan', AX, 660, '6b.1'),
    'C8': N('control', 'Tampilkan detail\nkurikulum', 900, 210, '6a.6 · 6b.5', lab='above'),
    'C10': N('control', 'Tampilkan target', 620, 310, '6a.2'),
    'C9': N('control', 'Ubah target', 620, 520, '6a.4 · 6a.5 · 6a.7'),
    'C11': N('control', 'Tautkan angkatan', 620, 700, '6b.2 · 6b.3 · 6b.4'),
    'Curriculum': N('entity', 'Curriculum', AE, 200, '6b.2 · 6b.4'),
    'OutcomeTarget': N('entity', 'OutcomeTarget', AE, 430, '6a.2 · 6a.4 · 6a.5'),
    'Cohort': N('entity', 'Cohort', AE, 660, '6b.3 · 6b.4'),
}
ALT_EDGES = [E('K', b) for b in ('B6', 'B7', 'B8')] + [
    # 6a: edit target
    E('B6', 'C10'), E('C10', 'OutcomeTarget'), E('C10', 'B7'),
    E('B7', 'C9', off=5), E('C9', 'OutcomeTarget'), E('C9', 'B7', '[galat]', off=5), E('C9', 'C8', '[berhasil]'),
    # 6b: tautkan angkatan
    E('B8', 'C11'), E('C11', 'Curriculum'), E('C11', 'Cohort'), E('C11', 'C8'),
    # tampilkan ulang halaman detail
    E('C8', 'Curriculum'), E('C8', 'OutcomeTarget'), E('C8', 'Cohort'), E('C8', 'B6'),
]
SPEC_ALT = {
    'title': 'Robustness diagram UC1 Mengelola Kurikulum — alternatif 6a dan 6b',
    'subtitle': '6a: mengubah ambang/target di web. 6b: menambah angkatan setelah impor. Keduanya dari Halaman Detail '
                'Kurikulum (langkah 6). Hitam putih.',
    'w': 1440, 'h': 860, 'nodes': ALT_NODES, 'edges': ALT_EDGES, 'legend': LEGEND, 'legend_xy': (24, 800),
}

DIAGRAMS = [('robustness-uc1-utama', SPEC_UTAMA), ('robustness-uc1-alternatif-6a-6b', SPEC_ALT)]
ALLOWED = {('actor', 'boundary'), ('boundary', 'control'), ('control', 'boundary'), ('control', 'entity'),
           ('control', 'control')}


def expand(refs):
    out = []
    for part in refs.replace(' ', '').split('·'):
        m = re.match(r'(\d+[a-z]?)\.(\d+)–\1\.(\d+)$', part)
        if m:
            out += [f'{m.group(1)}.{i}' for i in range(int(m.group(2)), int(m.group(3)) + 1)]
        elif part:
            out.append(part)
    return out


def rules(spec):
    """Hasil cek aturan ICONIX untuk satu gambar."""
    nodes, edges = spec['nodes'], spec['edges']
    kind = {k: n['kind'] for k, n in nodes.items()}
    used = {e['a'] for e in edges} | {e['b'] for e in edges}
    return {
        'tabrakan': check_robustness(spec),
        'sambungan terlarang': [(e['a'], e['b']) for e in edges if (kind[e['a']], kind[e['b']]) not in ALLOWED],
        'elemen tanpa garis': [k for k in nodes if k not in used],
        'jumlah': {t: sum(v == t for v in kind.values()) for t in ('actor', 'boundary', 'control', 'entity')},
        'garis': len(edges),
    }


def coverage():
    ids = [k for k in ALL if not k.startswith('P')]
    seen = {}
    for name, spec in DIAGRAMS:
        for n in spec['nodes'].values():
            for r in expand(n.get('refs', '')):
                seen.setdefault(r, set()).add(name)
    return [i for i in ids if i not in seen], sorted(set(seen) - set(ids))


if __name__ == '__main__':
    for name, spec in DIAGRAMS:
        r = rules(spec)
        print(name, r['jumlah'], 'garis', r['garis'])
        print('  tabrakan:', r['tabrakan'] or 'tidak ada')
        print('  sambungan terlarang:', r['sambungan terlarang'] or 'tidak ada')
        print('  elemen tanpa garis:', r['elemen tanpa garis'] or 'tidak ada')
        robustness(spec, OUT / f'{name}.png', OUT / f'{name}.puml')
    missing, unknown = coverage()
    print('kalimat yang tidak muncul di robustness:', missing or 'tidak ada')
    print('nomor kalimat tidak dikenal:', unknown or 'tidak ada')
