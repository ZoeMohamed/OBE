"""Membuat berkas UAT Kaprodi (data dummy, bukan data nyata).

    .venv/bin/python uat/buat_berkas_kaprodi.py

Menghasilkan uat/kerangka-uat.xlsx, uat/kerangka-salah.xlsx, dan uat/target-uat.xlsx.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

FOLDER = Path(__file__).resolve().parent / 'arsip-excel-lama'  # format lama, sebelum bimbingan 10 Des


def _save(name, sheets):
    wb = Workbook()
    wb.active.title = 'Petunjuk'
    wb.active.append(['Berkas UAT Kaprodi. Data dummy, bukan data nyata.'])
    for title, header, rows in sheets:
        ws = wb.create_sheet(title)
        ws.append(header)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for row in rows:
            ws.append(row)
    wb.save(FOLDER / name)
    print(FOLDER / name)


KURIKULUM = ['kode', 'versi', 'anggaran_poin']
MATA_KULIAH = ['kode', 'nama', 'sks', 'semester']
CPL = ['kode', 'pernyataan']
BOBOT = ['kode_mk', 'kode_cpl', 'bobot', 'alasan']

# Benar: KUR-UAT versi 1, tiga MK (IF001 sudah terdaftar dan dipakai ulang), dua CPL, empat bobot.
_save('kerangka-uat.xlsx', [
    ('Kurikulum', KURIKULUM, [['KUR-UAT', 1, 144]]),
    ('MataKuliah', MATA_KULIAH, [
        ['IF001', 'Pemrograman', 3, 1],
        ['UAT201', 'Uji Analisis Sistem', 3, 3],
        ['UAT202', 'Uji Proyek Perangkat Lunak', 4, 5],
    ]),
    ('CPL', CPL, [
        ['CPL-01', 'Menganalisis kebutuhan dan data'],
        ['CPL-02', 'Merancang dan membangun solusi perangkat lunak'],
    ]),
    ('Bobot', BOBOT, [
        ['IF001', 'CPL-02', 0.10, 'Latihan membangun program'],
        ['UAT201', 'CPL-01', 0.15, 'Analisis kebutuhan adalah inti mata kuliah'],
        ['UAT201', 'CPL-02', 0.05, 'Sebagian tugas berupa rancangan'],
        ['UAT202', 'CPL-02', 0.20, 'Proyek akhir membangun aplikasi'],
    ]),
])

# Salah: minimal satu galat di setiap sheet.
_save('kerangka-salah.xlsx', [
    ('Kurikulum', KURIKULUM, [['KUR-UAT', 0, 144]]),                      # versi 0
    ('MataKuliah', MATA_KULIAH, [
        ['IF001', 'Pemrograman', 4, 1],                                    # SKS beda dari yang terdaftar
        ['UAT201', 'Uji Analisis Sistem', 3, 9],                           # semester 9
    ]),
    ('CPL', CPL, [
        ['CPL-01', 'Menganalisis kebutuhan dan data'],
        ['CPL-02', ''],                                                    # pernyataan kosong
    ]),
    ('Bobot', BOBOT, [
        ['IF001', 'CPL-01', 0, 'Bobot nol'],                               # bobot 0
        ['UAT201', 'CPL-99', 0.1, 'CPL tidak ada'],                        # kode_cpl tidak dikenal
    ]),
])

# Target: dua CPL × satu periode.
_save('target-uat.xlsx', [
    ('Target', ['kode_cpl', 'periode', 'ambang', 'target'], [
        ['CPL-01', '2026/2027 GANJIL', 70, 75],
        ['CPL-02', '2026/2027 GANJIL', 65, 80],
    ]),
])
