"""Konverter workbook asesmen prodi → template OBELIKS (Kerangka + Data Akademik dalam satu berkas).

Workbook asesmen (contoh: Asesmen_CPL_Anonim.xlsx) memuat mata kuliah, CPL, bobot MK→CPL,
mahasiswa, kelas, dan nilai akhir. Konverter ini TIDAK menyimpan apa pun. Ia menghasilkan satu
berkas Excel yang:
- sheet Kurikulum, MataKuliah, CPL, Pemetaan_CPL → diunggah ke "Impor kerangka kurikulum";
- sheet Mahasiswa, Kelas, Peserta, Pengampu, Perwalian → diunggah ke "Impor data akademik kelas".
Kedua importer hanya membaca sheet miliknya, jadi berkas yang sama dipakai dua kali.

Yang tidak ada di workbook sengaja dikosongkan (pernyataan CPL) atau ditandai tebakan (SKS),
supaya Periksa menolak berkas sampai Kaprodi melengkapinya. Nilai akhir tidak dikonversi:
dosen mengunggah sheet mata kuliah langsung lewat "Unggah nilai" di kelasnya.
"""
import os
from decimal import Decimal
import tempfile

from django.core.exceptions import ValidationError
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from .akademik_import import BASIC_SHEETS
from .dosen_import import MAX_UPLOAD_BYTES, _bytes, _sheet
from .importers import _period_code, parse_cpl_workbook
from .kaprodi_import import FRAME_SHEETS, MAP_SHEET, _guide
from .models import *

FILL = PatternFill('solid', fgColor='FFF2CC')  # sel yang wajib diperiksa / dilengkapi


def parse_upload(data):
    if len(data) > MAX_UPLOAD_BYTES * 4:
        raise ValidationError('Berkas lebih dari 20 MB.')
    handle, path = tempfile.mkstemp(suffix='.xlsx')
    try:
        with os.fdopen(handle, 'wb') as f:
            f.write(data)
        try:
            return parse_cpl_workbook(path)
        except (ValueError, KeyError, IndexError, TypeError, StopIteration) as exc:
            raise ValidationError(f'Berkas bukan workbook asesmen yang dikenali: {exc}')
        except Exception:
            raise ValidationError('Berkas bukan workbook asesmen yang dikenali (perlu sheet Mhs-Smt1..4 dan sheet per mata kuliah).')
    finally:
        os.remove(path)


def _mark(ws, column_name, rows):
    header = [c.value for c in ws[1]]
    col = header.index(column_name) + 1
    for r in rows:
        ws.cell(row=r, column=col).fill = FILL


def build_conversion(parsed, program):
    year = parsed.cohort_year
    by_code = {}
    for course in parsed.courses:
        by_code.setdefault(course.code, []).append(course)
    existing = {c.code: c for c in Course.objects.filter(program=program, code__in=list(by_code))}
    cohort = Cohort.objects.filter(program=program, entry_year=year).select_related('curriculum').first()
    if cohort and not (Student.objects.filter(cohort=cohort).exists() or ClassSection.objects.filter(cohort=cohort).exists()):
        cohort = None  # angkatan kosong masih bisa ditautkan ke kurikulum baru

    course_rows, weight_rows, notes, guessed = [], [], [], []
    for code in sorted(by_code):
        sheets = sorted(by_code[code], key=lambda c: (c.semester, c.sheet))
        first = sheets[0]
        old = existing.get(code)
        sks = old.credits if old else max(1, int(max(w for _, w in first.mappings)))
        if not old:
            guessed.append(code)
        course_rows.append([code, old.name if old else first.name.title(), sks, first.semester])
        if len(sheets) > 1:
            notes.append(f'{code} muncul di {len(sheets)} sheet ({", ".join(f"{c.sheet} smt {c.semester}" for c in sheets)}); '
                         f'ditempatkan di semester {first.semester}. Ubah bila perlu.')
            others = {(c.sheet, tuple(c.mappings)) for c in sheets[1:] if c.mappings != first.mappings}
            for sheet, mappings in others:
                notes.append(f'{code}: bobot di {sheet} {[(cpl, float(w)) for cpl, w in mappings]} berbeda dari {first.sheet}; yang dipakai {first.sheet}.')
        for cpl, weight in first.mappings:
            weight_rows.append([code, cpl, float(weight), f'Dari workbook asesmen, sheet {first.sheet}'])
    cpls = sorted({cpl for c in parsed.courses for cpl, _ in c.mappings}, key=lambda x: (len(x), x))

    names = {s.nim: s.name for s in parsed.students}
    for course in parsed.courses:
        for r in course.results:
            names.setdefault(r.nim, r.name)
    classes, members = {}, set()
    for course in parsed.courses:
        for r in course.results:
            code = f'{course.sheet}-{r.class_code}'
            classes[code] = [code, course.code, _period_code(year, course.semester), year]
            members.add((code, r.nim))

    # AR-21: kontribusi pemetaan CPL dibatasi 0–1. Bobot mentah workbook (mis. 3) dibagi bobot terbesar,
    # sehingga perbandingan antarbobot (yang menentukan hasil hitung) tetap sama.
    top = max((Decimal(str(row[2])) for row in weight_rows), default=Decimal(0))
    if top > 1:
        for row in weight_rows:
            row[2] = float((Decimal(str(row[2])) / top).quantize(Decimal('0.00000001')))
        notes.append(f'Bobot workbook dinormalkan ke 0–1: setiap bobot dibagi bobot terbesar ({top.normalize()}). '
                     'Perbandingan antarbobot tetap.')
    wb = Workbook()
    guide = [
        f'Dibuat dari workbook asesmen angkatan {year}: {len(by_code)} mata kuliah, {len(cpls)} CPL, '
        f'{len(weight_rows)} pemetaan CPL, {len(names)} mahasiswa, {len(classes)} kelas, {len(members)} peserta.',
        'Berkas ini belum menyimpan apa pun. Sel berwarna kuning wajib diperiksa atau dilengkapi.',
        '',
        'LANGKAH',
        '1. Lengkapi sheet Kurikulum (kode dan versi), CPL (kolom pernyataan masih kosong), dan periksa SKS di MataKuliah.',
        '2. Menu Kurikulum → Impor kerangka kurikulum: unggah berkas INI → Periksa → Impor.',
        f'3. Di halaman kurikulum baru: Tautkan angkatan {year}.',
        '4. Isi sheet Pengampu (email dosen per kelas) dan Perwalian bila sudah diketahui; boleh menyusul.',
        '5. Di halaman yang sama: Impor data akademik kelas → unggah berkas INI lagi → Periksa → Impor.',
        '6. Impor target CPL seperti biasa.',
        '7. Dosen: susun RPS kelas dengan satu asesmen kode NA "Nilai Akhir", lalu Unggah nilai memakai',
        '   workbook asesmen asli; sistem mengambil sheet mata kuliah kelas itu sendiri.',
        '',
        'YANG TIDAK ADA DI WORKBOOK',
        '- Kode kurikulum dan versi: diisi contoh KUR-WB…; ganti sesuai keputusan prodi.',
        '- Pernyataan CPL: dikosongkan; Periksa akan menolak sampai diisi.',
        f'- SKS: {"ditebak dari bobot terbesar untuk " + ", ".join(guessed) if guessed else "diambil dari mata kuliah yang sudah terdaftar"}.',
        '- Email mahasiswa: dibuat dari NIM (alamat contoh, tanpa akun login).',
        '- Dosen pengampu dan dosen wali: tidak ada; isi sheet Pengampu dan Perwalian.',
        '- Ambang dan target: tidak ada; tetapkan lewat Impor target CPL.',
    ]
    if cohort:
        guide += ['', f'PERHATIAN: angkatan {year} sudah tertaut ke {cohort.curriculum.code} versi {cohort.curriculum.version}. '
                  'Angkatan yang sudah punya mahasiswa atau kelas tidak dapat dipindah ke kurikulum baru; '
                  'langkah 3 dan 5 akan ditolak sampai prodi memutuskan kurikulum angkatan ini.']
    if notes or parsed.warnings:
        guide += ['', 'CATATAN DARI WORKBOOK'] + [f'- {n}' for n in notes] + [f'- {w}' for w in parsed.warnings]
    _guide(wb, f'Hasil konversi workbook asesmen angkatan {year}', guide)

    ws = _sheet(wb, 'Kurikulum', FRAME_SHEETS['Kurikulum'], [[f'KUR-WB{year}', 1, 144]], [18, 10, 16])
    _mark(ws, 'kode', [2])
    ws = _sheet(wb, 'MataKuliah', FRAME_SHEETS['MataKuliah'], course_rows, [12, 44, 8, 10])
    _mark(ws, 'sks', [i + 2 for i, row in enumerate(course_rows) if row[0] in guessed])
    ws = _sheet(wb, 'CPL', FRAME_SHEETS['CPL'], [[code, None] for code in cpls], [12, 80])
    _mark(ws, 'pernyataan', range(2, len(cpls) + 2))
    _sheet(wb, MAP_SHEET, FRAME_SHEETS[MAP_SHEET], weight_rows, [12, 12, 12, 50])
    _sheet(wb, 'Mahasiswa', BASIC_SHEETS['Mahasiswa'],
           [[nim, names[nim], f'{nim}@mahasiswa.example.invalid', year] for nim in sorted(names)], [18, 32, 40, 10])
    _sheet(wb, 'Kelas', BASIC_SHEETS['Kelas'], [classes[k] for k in sorted(classes)], [16, 12, 20, 10])
    _sheet(wb, 'Pengampu', BASIC_SHEETS['Pengampu'], [], [16, 32])
    _sheet(wb, 'Peserta', BASIC_SHEETS['Peserta'], sorted(members), [16, 18])
    _sheet(wb, 'Perwalian', BASIC_SHEETS['Perwalian'], [], [18, 32, 12, 12])
    _sheet(wb, 'Daftar_Kelas', ['kode_kelas', 'mata_kuliah', 'periode', 'jumlah_peserta'],
           [[k, classes[k][1], classes[k][2], sum(1 for c, _ in members if c == k)] for k in sorted(classes)],
           [16, 12, 20, 14])
    summary = {'year': year, 'courses': len(by_code), 'cpls': len(cpls), 'weights': len(weight_rows),
               'students': len(names), 'classes': len(classes), 'members': len(members),
               'cohort_taken': bool(cohort), 'notes': len(notes) + len(parsed.warnings)}
    return _bytes(wb), summary
