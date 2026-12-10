"""Tampilan petunjuk di template Excel: sheet Petunjuk (Kaprodi) dan pita petunjuk di atas sheet RPS/Nilai (Dosen).

Isi petunjuk tetap berupa daftar kalimat biasa. Bentuk barisnya menentukan tampilannya:
    'JUDUL BAGIAN'            huruf besar semua     → pita judul bagian
    'Kurikulum: aturan …'     nama sheet + titik dua → tabel dua kolom (sheet | aturan)
    '1. langkah …'            nomor                  → langkah bernomor
    '- catatan …'             tanda hubung           → butir
    '   lanjutan …'           diawali 3 spasi        → lanjutan baris sebelumnya
    ''                        kosong                 → jarak
    kalimat lain                                     → paragraf
Sheet ini tidak dibaca saat impor, jadi tampilannya boleh diubah tanpa memengaruhi pemeriksaan berkas.
"""
import re

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

TITLE_FILL = PatternFill('solid', fgColor='1F4E78')
SECTION_FILL = PatternFill('solid', fgColor='D9E1F2')
TOPIC_FILL = PatternFill('solid', fgColor='F2F2F2')
NOTE_FILL = PatternFill('solid', fgColor='F7F9FC')
LINE = Side(style='thin', color='BFBFBF')
TOPIC = re.compile(r'^([A-Za-z_]+): (.+)$')
STEP = re.compile(r'^(\d+)\. (.+)$')
BULLET = re.compile(r'^- (.+)$')
SECTION = re.compile(r'^[A-Z][A-Z0-9 ,/–-]+$')
TOP = Alignment(wrap_text=True, vertical='top')


def _height(text, width):
    """Perkiraan tinggi baris untuk teks yang dibungkus (Excel tidak menghitung sendiri untuk sel gabungan)."""
    return 15 * max(1, -(-len(text or '') // max(1, int(width * 1.25))))


def write_guide_sheet(wb, title, lines):
    """Isi sheet pertama menjadi sheet Petunjuk yang rapi: kolom A topik, kolom B isi."""
    ws = wb.active
    ws.title = 'Petunjuk'
    ws.sheet_view.showGridLines = False
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 100
    wide = 120  # lebar gabungan A+B

    def row(a=None, b=None, merge=False):
        ws.append([a, b])
        r = ws.max_row
        if merge:
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        for c in ws[r][:2]:
            c.alignment = TOP
        ws.row_dimensions[r].height = _height(a if merge else b, wide if merge else 100)
        return ws[r][0], ws[r][1]

    a, b = row(title, merge=True)
    a.font = Font(bold=True, size=14, color='FFFFFF')
    a.fill = b.fill = TITLE_FILL
    a.alignment = Alignment(vertical='center', indent=1)
    ws.row_dimensions[ws.max_row].height = 28
    kind = None
    for line in lines:
        if not line.strip():
            # Jangan ws.append([]): tanpa sel, max_row tidak bertambah dan tinggi 8 jatuh ke baris teks di atasnya.
            ws.append([None, None])
            ws.row_dimensions[ws.max_row].height = 8
            kind = None
        elif SECTION.match(line):
            a, b = row(line, merge=True)
            a.font = Font(bold=True, color='1F3864')
            a.fill = b.fill = SECTION_FILL
            a.alignment = Alignment(vertical='center', indent=1)
            ws.row_dimensions[ws.max_row].height = 20
            kind = None
        elif line.startswith('   ') and kind == 'topic':
            a, b = row(None, line.strip())
            a.fill = TOPIC_FILL
            a.border = Border(left=LINE)
        elif line.startswith('   ') and kind == 'item':
            a, b = row('      ' + line.strip(), merge=True)  # spasi, bukan indent: tampil sama di semua penampil
        elif (m := TOPIC.match(line)):
            a, b = row(m[1], m[2])
            a.font = Font(bold=True)
            a.fill = TOPIC_FILL
            a.border = Border(left=LINE)
            kind = 'topic'
        elif (m := STEP.match(line)) or (m := BULLET.match(line)):
            mark = f'{m[1]}.' if m.re is STEP else '•'
            a, b = row(f'{mark}  {m[m.re.groups]}', merge=True)
            a.alignment = Alignment(wrap_text=True, vertical='top', indent=1)
            kind = 'item'
        else:
            a, b = row(line, merge=True)
            a.alignment = Alignment(wrap_text=True, vertical='top', indent=3 if line.startswith('   ') else 0)
            a.font = Font(color='404040')
            kind = None
    return ws


def style_guide_band(ws, first_row, last_row, columns):
    """Rapikan baris judul dan petunjuk di atas sheet isian (RPS_Kelas, Nilai): gabung selebar tabel, beri latar."""
    width = sum(ws.column_dimensions[chr(64 + c)].width or 13 for c in range(1, columns + 1))
    title = ws.cell(row=first_row, column=1)
    ws.merge_cells(start_row=first_row, start_column=1, end_row=first_row, end_column=columns)
    title.font = Font(bold=True, size=13, color='FFFFFF')
    title.alignment = Alignment(vertical='center', indent=1)
    for c in range(1, columns + 1):
        ws.cell(row=first_row, column=c).fill = TITLE_FILL
    ws.row_dimensions[first_row].height = 26
    for r in range(first_row + 1, last_row + 1):
        cell = ws.cell(row=r, column=1)
        if cell.value and not str(cell.value).startswith('•'):
            cell.value = f'•  {cell.value}'
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=columns)
        cell.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
        cell.font = Font(color='404040')
        for c in range(1, columns + 1):
            ws.cell(row=r, column=c).fill = NOTE_FILL
        ws.row_dimensions[r].height = max(18, _height(cell.value, width))
