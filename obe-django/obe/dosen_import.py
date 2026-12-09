"""Alur Dosen Pengampu lewat Excel: template RPS kelas dan template nilai kelas.

K-07..K-10 diisi lewat satu berkas RPS, K-12 lewat satu berkas nilai. Setiap impor
memeriksa seluruh isi lebih dulu; bila ada satu kesalahan, tidak ada yang disimpan.
Hasil impor selalu berstatus Draft, sehingga Draft berfungsi sebagai pratinjau.
"""
import hashlib
import io
import re
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from .models import *
from .permissions import require_role
from .services import audit, check_rps_complete, imported_semester_for_period

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
RUBRIC_NAME = 'Rubrik bawaan (skor total)'

RPS_SHEETS = {
    'RPS': ['judul'],
    'Pertemuan': ['minggu', 'materi', 'metode', 'menit'],
    'CPMK': ['kode', 'pernyataan', 'ranah_bloom', 'level_bloom'],
    'CPMK_CPL': ['kode_cpmk', 'kode_cpl', 'kontribusi', 'alasan'],
    'Asesmen': ['kode', 'nama', 'jenis', 'bobot', 'skor_maks', 'batas_waktu'],
    'Asesmen_CPMK': ['kode_asesmen', 'kode_cpmk', 'bobot'],
}

RPS_GUIDE = [
    'Template RPS kelas. Isi sheet RPS, Pertemuan, CPMK, CPMK_CPL, Asesmen, dan Asesmen_CPMK.',
    'Jangan mengubah judul kolom di baris pertama.',
    'Pertemuan: tepat 16 baris, minggu 1 sampai 16.',
    'CPMK: level_bloom 1 sampai 6.',
    'CPMK_CPL: kode_cpl hanya boleh yang ada di sheet Daftar_CPL (bobot Kaprodi yang sudah disetujui).',
    'Asesmen: jumlah bobot semua asesmen harus 1. Kolom batas_waktu boleh kosong.',
    'Asesmen_CPMK: setiap asesmen dibagi ke CPMK dengan jumlah bobot 1.',
    'Setiap unggahan membuat versi RPS baru berstatus Draft. Periksa di halaman kelas, lalu tekan Ajukan RPS.',
]

SCORE_GUIDE = [
    'Template nilai kelas. Isi skor mentah di bawah kode asesmen, satu baris per mahasiswa.',
    'Jangan mengubah kolom nim dan baris judul.',
    'Sel kosong dilewati. Skor harus di antara 0 dan skor maksimum asesmen.',
    'Nilai yang sudah Released tidak diubah.',
    'Hasil unggahan berstatus Draft. Periksa di halaman kelas, lalu tekan Rilis semua nilai.',
]


# ---------------------------------------------------------------- utilitas

def _program_id(cl):
    return cl.curriculum_course.curriculum.program_id


def latest_rps(class_id):
    return Rps.objects.filter(class_ref_id=class_id).order_by('-version').first()


def verified_rps(class_id):
    return Rps.objects.filter(class_ref_id=class_id, status='Verified').order_by('-version').first()


def approved_course_maps(cl):
    """Bobot CPL–MK milik Kaprodi yang boleh dipakai kelas ini: versi Approved terbaru per CPL."""
    chosen = {}
    for m in (CourseCplMap.objects.filter(curriculum_course=cl.curriculum_course, status='Approved')
              .select_related('cpl').order_by('cpl__code', '-version')):
        chosen.setdefault(m.cpl.code, m)
    return chosen


def _number(value):
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip().replace(',', '.')
    if not text:
        return None
    try:
        number = Decimal(text)
        return number if number.is_finite() else None
    except InvalidOperation:
        return None


def _show(value):
    """Angka untuk pesan: 100 bukan 1E+2, 0.9 bukan 0.90000000."""
    return format(Decimal(value).normalize(), 'f')


def _text(value):
    if value is None:
        return ''
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def _plain(value):
    """Decimal dari basis data menjadi angka biasa untuk sel Excel."""
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral() else float(value)
    return value


def _open_workbook(data):
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValidationError('Berkas lebih dari 5 MB.')
    try:
        return load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    except Exception:
        raise ValidationError('Berkas bukan Excel .xlsx yang valid.')


def _read_table(wb, sheet, columns, errors):
    """Baca sheet bertajuk; kembalikan list (nomor_baris, dict). Baris kosong dilewati."""
    if sheet not in wb.sheetnames:
        errors.append(f'Sheet "{sheet}" tidak ditemukan.')
        return []
    rows = wb[sheet].iter_rows(values_only=True)
    header = [_text(h).lower() for h in (next(rows, None) or [])]
    missing = [c for c in columns if c not in header]
    if missing:
        errors.append(f'Sheet "{sheet}": kolom {", ".join(missing)} tidak ditemukan di baris 1.')
        return []
    index = {c: header.index(c) for c in columns}
    out = []
    for number, row in enumerate(rows, start=2):
        row = list(row) + [None] * len(header)
        item = {c: row[i] for c, i in index.items()}
        if all(_text(v) == '' for v in item.values()):
            continue
        out.append((number, item))
    return out


def _sheet(wb, title, columns, rows, widths=None):
    ws = wb.create_sheet(title)
    ws.append(columns)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in rows:
        ws.append([_plain(v) for v in row])
    ws.freeze_panes = 'A2'
    for i, width in enumerate(widths or [], start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    return ws


def _guide(wb, lines, cl):
    ws = wb.active
    ws.title = 'Petunjuk'
    ws.append([f'Kelas {cl.code} · {cl.curriculum_course.course.code} {cl.curriculum_course.course.name} · {cl.period.code}'])
    ws['A1'].font = Font(bold=True)
    for line in lines:
        ws.append([line])
    ws.column_dimensions['A'].width = 110


def _bytes(wb):
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


# ---------------------------------------------------------------- template

def build_rps_template(cl, source=None):
    """Template RPS terisi: memakai isi RPS terbaru kelas bila ada."""
    rps = source if source is not None else latest_rps(cl.id)
    reused = rps is not None and rps.class_ref_id != cl.id
    wb = Workbook()
    _guide(wb, RPS_GUIDE, cl)
    course = cl.curriculum_course.course
    title = rps.title if rps and not reused else f'RPS {course.name} {cl.period.code}'
    _sheet(wb, 'RPS', RPS_SHEETS['RPS'], [[title]], [60])
    meetings = {m.week: m for m in RpsMeeting.objects.filter(rps=rps)} if rps else {}
    _sheet(wb, 'Pertemuan', RPS_SHEETS['Pertemuan'],
           [[w, getattr(meetings.get(w), 'topic', ''), getattr(meetings.get(w), 'method', ''),
             getattr(meetings.get(w), 'minutes', '')] for w in range(1, 17)], [9, 50, 25, 9])
    outcomes = list(RpsCpmk.objects.filter(rps=rps).select_related('cpmk').order_by('cpmk__code')) if rps else []
    _sheet(wb, 'CPMK', RPS_SHEETS['CPMK'],
           [[o.cpmk.code, o.cpmk.statement, o.cpmk.bloom_domain, o.cpmk.bloom_level] for o in outcomes],
           [12, 60, 14, 12])
    links = (CpmkCplMap.objects.filter(rps_cpmk__rps=rps).select_related('rps_cpmk__cpmk', 'course_cpl_map__cpl')
             .order_by('rps_cpmk__cpmk__code', 'course_cpl_map__cpl__code')) if rps else []
    _sheet(wb, 'CPMK_CPL', RPS_SHEETS['CPMK_CPL'],
           [[m.rps_cpmk.cpmk.code, m.course_cpl_map.cpl.code, m.contribution, m.rationale] for m in links],
           [12, 12, 12, 50])
    assessments = list(Assessment.objects.filter(rps=rps).order_by('code')) if rps else []
    _sheet(wb, 'Asesmen', RPS_SHEETS['Asesmen'],
           [[a.code, a.name, a.type, a.course_weight, a.max_score,
             None if reused else timezone.localtime(a.due_at).replace(tzinfo=None)] for a in assessments],
           [10, 36, 12, 9, 11, 20])
    parts = (AssessmentCpmkMap.objects.filter(assessment__rps=rps).select_related('assessment', 'rps_cpmk__cpmk')
             .order_by('assessment__code', 'rps_cpmk__cpmk__code')) if rps else []
    _sheet(wb, 'Asesmen_CPMK', RPS_SHEETS['Asesmen_CPMK'],
           [[p.assessment.code, p.rps_cpmk.cpmk.code, p.weight] for p in parts], [14, 12, 9])
    _sheet(wb, 'Daftar_CPL', ['kode_cpl', 'pernyataan', 'bobot_mk_dari_kaprodi'],
           [[code, m.cpl.statement, m.contribution] for code, m in approved_course_maps(cl).items()],
           [12, 70, 22])
    return _bytes(wb)


def build_score_template(cl):
    rps = verified_rps(cl.id)
    if not rps:
        raise ValidationError('Template nilai baru tersedia setelah RPS diverifikasi GPM.')
    assessments = list(Assessment.objects.filter(rps=rps, status='Published').order_by('code'))
    enrollments = list(Enrollment.objects.filter(class_ref=cl).select_related('student__user').order_by('student__nim'))
    latest = {}
    for s in Score.objects.filter(enrollment__class_ref=cl, assessment__in=assessments).order_by('attempt'):
        latest[(s.enrollment_id, s.assessment_id)] = s.raw_score
    wb = Workbook()
    _guide(wb, SCORE_GUIDE, cl)
    _sheet(wb, 'Nilai', ['nim', 'nama'] + [a.code for a in assessments],
           [[e.student.nim, e.student.user.name] + [latest.get((e.id, a.id), '') for a in assessments]
            for e in enrollments], [14, 30] + [10] * len(assessments))
    _sheet(wb, 'Asesmen', ['kode', 'nama', 'skor_maks'],
           [[a.code, a.name, a.max_score] for a in assessments], [10, 40, 11])
    return _bytes(wb)


# ---------------------------------------------------------------- impor RPS

def _parse_rps(wb, cl, errors):
    tables = {name: _read_table(wb, name, cols, errors) for name, cols in RPS_SHEETS.items()}
    if errors:
        return None
    allowed = approved_course_maps(cl)

    title_rows = tables['RPS']
    title = _text(title_rows[0][1]['judul']) if title_rows else ''
    if not title:
        errors.append('Sheet "RPS": judul wajib diisi.')

    meetings, weeks = [], set()
    for n, r in tables['Pertemuan']:
        week = _number(r['minggu']); minutes = _number(r['menit'])
        if week is None or week != week.to_integral() or not 1 <= week <= 16:
            errors.append(f'Pertemuan baris {n}: minggu harus 1–16.'); continue
        week = int(week)
        if week in weeks:
            errors.append(f'Pertemuan baris {n}: minggu {week} ditulis dua kali.')
        weeks.add(week)
        if not _text(r['materi']) or not _text(r['metode']):
            errors.append(f'Pertemuan minggu {week}: materi dan metode wajib diisi.')
        if minutes is None or minutes <= 0 or minutes != minutes.to_integral():
            errors.append(f'Pertemuan minggu {week}: menit harus bilangan bulat lebih dari 0.')
        meetings.append({'week': week, 'topic': _text(r['materi']), 'method': _text(r['metode']),
                         'minutes': int(minutes) if minutes else 0})
    if weeks != set(range(1, 17)):
        errors.append(f'Pertemuan: harus tepat 16 minggu (1–16); sekarang {len(weeks)} minggu terisi.')

    cpmks = {}
    for n, r in tables['CPMK']:
        code = _text(r['kode']); level = _number(r['level_bloom'])
        if not code:
            errors.append(f'CPMK baris {n}: kode wajib diisi.'); continue
        if code in cpmks:
            errors.append(f'CPMK baris {n}: kode {code} ditulis dua kali.')
        if not _text(r['pernyataan']) or not _text(r['ranah_bloom']):
            errors.append(f'CPMK {code}: pernyataan dan ranah_bloom wajib diisi.')
        if level is None or level != level.to_integral() or not 1 <= level <= 6:
            errors.append(f'CPMK {code}: level_bloom harus 1–6.')
        cpmks[code] = {'statement': _text(r['pernyataan']), 'domain': _text(r['ranah_bloom']),
                       'level': int(level) if level is not None and level == level.to_integral() else 0}
    if not cpmks:
        errors.append('CPMK: minimal satu CPMK.')

    links, pairs = [], set()
    for n, r in tables['CPMK_CPL']:
        cpmk = _text(r['kode_cpmk']); cpl = _text(r['kode_cpl']); value = _number(r['kontribusi'])
        if cpmk not in cpmks:
            errors.append(f'CPMK_CPL baris {n}: CPMK "{cpmk}" tidak ada di sheet CPMK.')
        if cpl not in allowed:
            errors.append(f'CPMK_CPL baris {n}: CPL "{cpl}" tidak punya bobot Approved untuk mata kuliah ini. Lihat sheet Daftar_CPL.')
        if value is None or value <= 0:
            errors.append(f'CPMK_CPL baris {n}: kontribusi harus angka lebih dari 0.')
        if (cpmk, cpl) in pairs:
            errors.append(f'CPMK_CPL baris {n}: pasangan {cpmk}–{cpl} ditulis dua kali.')
        pairs.add((cpmk, cpl))
        links.append({'cpmk': cpmk, 'cpl': cpl, 'value': value,
                      'rationale': _text(r['alasan']) or 'Diimpor dari template RPS kelas'})
    for code in cpmks:
        if not any(l['cpmk'] == code for l in links):
            errors.append(f'CPMK {code} belum dipetakan ke CPL mana pun.')

    assessments = {}
    for n, r in tables['Asesmen']:
        code = _text(r['kode']); weight = _number(r['bobot']); top = _number(r['skor_maks'])
        if not code:
            errors.append(f'Asesmen baris {n}: kode wajib diisi.'); continue
        if code in assessments:
            errors.append(f'Asesmen baris {n}: kode {code} ditulis dua kali.')
        if not _text(r['nama']) or not _text(r['jenis']):
            errors.append(f'Asesmen {code}: nama dan jenis wajib diisi.')
        if weight is None or not 0 < weight <= 1:
            errors.append(f'Asesmen {code}: bobot harus lebih dari 0 dan paling besar 1.')
        if top is None or top <= 0:
            errors.append(f'Asesmen {code}: skor_maks harus lebih dari 0.')
        due = r['batas_waktu']
        if isinstance(due, datetime):
            due_at = due
        elif isinstance(due, date):
            due_at = datetime.combine(due, time(9, 0))
        elif _text(due) == '':
            due_at = datetime.combine(cl.period.ends_on, time(9, 0))
        else:
            errors.append(f'Asesmen {code}: batas_waktu harus tanggal Excel atau dikosongkan.'); due_at = None
        if due_at is not None and timezone.is_naive(due_at):
            due_at = timezone.make_aware(due_at)
        assessments[code] = {'name': _text(r['nama']), 'type': _text(r['jenis']), 'weight': weight,
                             'max': top, 'due_at': due_at}
    if not assessments:
        errors.append('Asesmen: minimal satu asesmen.')
    total = sum((a['weight'] for a in assessments.values() if a['weight'] is not None), Decimal(0))
    if assessments and total != 1:
        errors.append(f'Jumlah bobot asesmen harus 1; sekarang {_show(total)}.')

    parts, part_pairs = [], set()
    for n, r in tables['Asesmen_CPMK']:
        code = _text(r['kode_asesmen']); cpmk = _text(r['kode_cpmk']); weight = _number(r['bobot'])
        if code not in assessments:
            errors.append(f'Asesmen_CPMK baris {n}: asesmen "{code}" tidak ada di sheet Asesmen.')
        if cpmk not in cpmks:
            errors.append(f'Asesmen_CPMK baris {n}: CPMK "{cpmk}" tidak ada di sheet CPMK.')
        if weight is None or not 0 < weight <= 1:
            errors.append(f'Asesmen_CPMK baris {n}: bobot harus lebih dari 0 dan paling besar 1.')
        if (code, cpmk) in part_pairs:
            errors.append(f'Asesmen_CPMK baris {n}: pasangan {code}–{cpmk} ditulis dua kali.')
        part_pairs.add((code, cpmk))
        parts.append({'assessment': code, 'cpmk': cpmk, 'weight': weight})
    for code in assessments:
        mine = [p['weight'] for p in parts if p['assessment'] == code and p['weight'] is not None]
        if not mine:
            errors.append(f'Asesmen {code} belum dipetakan ke CPMK.')
        elif sum(mine, Decimal(0)) != 1:
            errors.append(f'Asesmen {code}: jumlah bobot ke CPMK harus 1; sekarang {_show(sum(mine, Decimal(0)))}.')
    for code in cpmks:
        if not any(p['cpmk'] == code for p in parts):
            errors.append(f'CPMK {code} belum diukur oleh asesmen mana pun.')

    return {'title': title, 'meetings': meetings, 'cpmks': cpmks, 'links': links,
            'assessments': assessments, 'parts': parts, 'allowed': allowed}


@transaction.atomic
def import_rps_workbook(user, class_id, data, filename=''):
    """K-07..K-10: satu unggahan = satu versi RPS baru berstatus Draft."""
    cl = ClassSection.objects.select_for_update().select_related('curriculum_course__course', 'curriculum_course__curriculum',
                                             'period').get(pk=class_id)
    actor = require_role(user, ['DOSEN_PENGAMPU'], cl.id)
    # CPMK versions are shared by parallel classes of the same course.
    Course.objects.select_for_update().get(pk=cl.curriculum_course.course_id)
    previous = latest_rps(cl.id)
    if previous and previous.status == 'Submitted':
        raise ValidationError('RPS sedang menunggu verifikasi GPM. Unggah ulang setelah diverifikasi atau dikembalikan.')
    errors = []
    parsed = _parse_rps(_open_workbook(data), cl, errors)
    if errors:
        raise ValidationError(errors[:30] + ([f'… dan {len(errors) - 30} kesalahan lain.'] if len(errors) > 30 else []))

    version = previous.version + 1 if previous else 1
    rps = Rps.objects.create(class_ref=cl, version=version, title=parsed['title'], status='Draft', author=actor)
    RpsMeeting.objects.bulk_create([RpsMeeting(rps=rps, **m) for m in parsed['meetings']])
    course = cl.curriculum_course.course
    outcome = {}
    for code, c in parsed['cpmks'].items():
        last = Cpmk.objects.filter(course=course, code=code).order_by('-version').first()
        same = last and (last.statement, last.bloom_domain, last.bloom_level) == (c['statement'], c['domain'], c['level'])
        cpmk = last if same else Cpmk.objects.create(
            course=course, code=code, statement=c['statement'], bloom_domain=c['domain'],
            bloom_level=c['level'], version=(last.version + 1) if last else 1, status='Active')
        outcome[code] = RpsCpmk.objects.create(rps=rps, cpmk=cpmk)
    # Persetujuan berada di tingkat RPS: baris ini baru dipakai perhitungan setelah RPS Verified.
    CpmkCplMap.objects.bulk_create([
        CpmkCplMap(rps_cpmk=outcome[l['cpmk']], course_cpl_map=parsed['allowed'][l['cpl']],
                   contribution=l['value'], rationale=l['rationale'], status='Approved')
        for l in parsed['links']])
    made = {}
    for code, a in parsed['assessments'].items():
        made[code] = Assessment.objects.create(rps=rps, code=code, name=a['name'], type=a['type'],
                                               course_weight=a['weight'], max_score=a['max'],
                                               status='Published', due_at=a['due_at'])
        rubric = Rubric.objects.create(assessment=made[code], version=1, name=RUBRIC_NAME, status='Published')
        RubricItem.objects.create(rubric=rubric, criterion='Skor total', max_score=a['max'])
    AssessmentCpmkMap.objects.bulk_create([
        AssessmentCpmkMap(assessment=made[p['assessment']], rps_cpmk=outcome[p['cpmk']], weight=p['weight'])
        for p in parsed['parts']])
    check_rps_complete(rps)  # jaring pengaman: impor berhasil berarti siap diajukan
    counts = {'pertemuan': len(parsed['meetings']), 'cpmk': len(outcome), 'cpmk_cpl': len(parsed['links']),
              'asesmen': len(made), 'asesmen_cpmk': len(parsed['parts'])}
    audit(actor, 'ImportRPS', {'versi_sebelumnya': previous.version if previous else None},
          {'versi': version, 'berkas': filename, 'sha256': hashlib.sha256(data).hexdigest(), 'jumlah': counts},
          rps=rps)
    return rps, counts


# ---------------------------------------------------------------- impor nilai

# Kolom identitas atau turunan pada berkas luar; tidak pernah dianggap skor asesmen.
NON_SCORE_HEADERS = {
    'no', 'nim', 'nama', 'nama mahasiswa', 'kelas', 'ang', 'angkatan', 'semester', 'smt', 'status',
    'keputusan', 'nilai akhir huruf', 'nilai bobot 0 4', 'poinbiner', 'poinfuzzy', 'poin', 'keterangan',
}
FINAL_HEADERS = {'nilai akhir angka', 'nilai akhir'}
# Judul asli bisa berekor keterangan, misalnya "Nilai Akhir Angka (0,00-100,00)".
NON_SCORE_PREFIXES = ('nilai akhir huruf', 'nilai bobot')


def _is_final(norm):
    return norm == 'nilai akhir' or norm.startswith('nilai akhir angka')
HEADER_SCAN_ROWS = 15


def _norm(value):
    return ' '.join(re.sub(r'[^0-9a-z]+', ' ', _text(value).lower()).split())


def _core(value):
    words = _norm(value).split()
    return ' '.join(words[1:] if words[:1] == ['nilai'] else words)


def _rubric_items(assessments, errors):
    items = {}
    for a in assessments:
        rubric = Rubric.objects.filter(assessment=a, status='Published').order_by('-version').first()
        parts = list(RubricItem.objects.filter(rubric=rubric)) if rubric else []
        if len(parts) != 1:
            errors.append(f'Asesmen {a.code} memakai rubrik dengan {len(parts)} kriteria; impor nilai hanya untuk rubrik satu kriteria.')
        else:
            items[a.id] = parts[0]
    return items


def _template_cells(wb, cl, rps, assessments, enrolled, errors):
    """Template OBELIKS: sheet Nilai, kolom nim lalu kode asesmen. Perilaku lama, tidak diubah."""
    rows = wb['Nilai'].iter_rows(values_only=True)
    header = [_text(h) for h in (next(rows, None) or [])]
    if not header or header[0].lower() != 'nim':
        raise ValidationError('Sheet "Nilai": kolom pertama di baris 1 harus "nim".')
    by_code = {a.code: a for a in assessments}
    columns = {}
    for i, code in enumerate(header[1:], start=1):
        if code.lower() == 'nama' or code == '':
            continue
        if code not in by_code:
            errors.append(f'Kolom "{code}" bukan kode asesmen RPS versi {rps.version}.')
        else:
            columns[i] = by_code[code]
    if not columns:
        errors.append('Tidak ada kolom kode asesmen.')
    cells, seen = [], set()
    for n, row in enumerate(rows, start=2):
        row = list(row) + [None] * len(header)
        nim = _text(row[0])
        if nim == '' and all(_text(row[i]) == '' for i in columns):
            continue
        if nim not in enrolled:
            errors.append(f'Baris {n}: NIM "{nim}" bukan peserta kelas {cl.code}.'); continue
        if nim in seen:
            errors.append(f'Baris {n}: NIM {nim} ditulis dua kali.')
        seen.add(nim)
        for i, a in columns.items():
            raw = row[i]
            if _text(raw) == '':
                continue
            value = _number(raw)
            if value is None or value < 0 or value > a.max_score:
                errors.append(f'{nim} {a.code}: skor harus 0–{_show(a.max_score)}; tertulis "{_text(raw)}".'); continue
            cells.append((enrolled[nim], a, value))
    return cells, {'format': 'template OBELIKS', 'kolom': [], 'dilewati': 0, 'sheet': 'Nilai'}


def _course_codes(top_rows):
    """Kode MK di atas baris judul. SIAP: 'Mata Kuliah : KODE - Nama'. Sheet MK workbook: sel kode pendek."""
    siap, short = None, set()
    for row in top_rows:
        cells = [_text(v) for v in row]
        for i, text in enumerate(cells):
            if siap is None and _norm(text).startswith('mata kuliah'):
                rest = ' '.join([text.split(':', 1)[1] if ':' in text else ''] + cells[i + 1:i + 3])
                match = re.search(r'([A-Za-z][A-Za-z0-9]*)\s*-', rest)
                if match:
                    siap = match.group(1)
            if re.fullmatch(r'[A-Z][A-Z0-9]{1,11}', text):
                short.add(text)
    return siap, short


def _match_columns(header, assessments, nim_col, errors, where):
    mapping, notes = {}, []
    final_col = next((i for i, h in enumerate(header) if _is_final(_norm(h))), None)
    for i, h in enumerate(header):
        norm = _norm(h)
        if i in (nim_col, final_col) or not norm or norm in NON_SCORE_HEADERS or norm.startswith(NON_SCORE_PREFIXES):
            continue
        core = _core(h)
        exact = [a for a in assessments if {norm, core} & {_norm(a.code), _norm(a.name), _norm(a.type)}]
        words = set(core.split())
        loose = [a for a in assessments if words and words <= set(_norm(a.name).split())]
        found = exact if exact else loose
        if len(found) == 1:
            mapping[i] = found[0]
        elif len(found) > 1:
            errors.append(f'{where}: kolom "{h}" cocok dengan lebih dari satu asesmen ({", ".join(a.code for a in found)}). Samakan judul kolom dengan kode asesmen.')
        else:
            notes.append(h)
    if final_col is not None:
        target = [a for a in assessments if _norm(a.code) == 'na' or _norm(a.name) in FINAL_HEADERS or _norm(a.type) in FINAL_HEADERS]
        if not target and len(assessments) == 1 and assessments[0] not in mapping.values():
            target = assessments
        if len(target) == 1 and target[0] not in mapping.values():
            mapping[final_col] = target[0]
    used = list(mapping.values())
    for a in set(used):
        if used.count(a) > 1:
            errors.append(f'{where}: asesmen {a.code} dipetakan oleh lebih dari satu kolom.')
    return mapping, notes


def _external_cells(wb, cl, rps, assessments, enrolled, errors):
    """Ekspor SIAP atau sheet MK workbook asesmen: cari baris judul ber-NIM, cocokkan kolom ke asesmen."""
    course_code = cl.curriculum_course.course.code
    candidates = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        head = next((r for r, row in enumerate(rows[:HEADER_SCAN_ROWS])
                     if any(_norm(v) == 'nim' for v in row)), None)
        if head is None:
            continue
        header = [_text(v) for v in rows[head]]
        nim_col = next(i for i, h in enumerate(header) if _norm(h) == 'nim')
        siap, short = _course_codes(rows[:head])
        local = []
        mapping, notes = _match_columns(header, assessments, nim_col, local, f'Sheet {ws.title}')
        members = sum(1 for row in rows[head + 1:] if len(row) > nim_col and _text(row[nim_col]) in enrolled)
        candidates.append({'ws': ws.title, 'rows': rows, 'head': head, 'header': header, 'nim': nim_col,
                           'siap': siap, 'short': short, 'mapping': mapping, 'notes': notes,
                           'errors': local, 'members': members,
                           'code_ok': siap == course_code or course_code in short})
    if not candidates:
        raise ValidationError('Berkas tidak dikenali: tidak ada sheet "Nilai" (template OBELIKS) maupun baris judul '
                              'berisi kolom NIM (ekspor SIAP atau sheet mata kuliah).')
    usable = [c for c in candidates if c['mapping']]
    matching = [c for c in usable if c['code_ok']]
    pool = matching or (usable if len(usable) == 1 else [])
    if not pool:
        listed = [f'{c["ws"]} ({c["siap"] or "/".join(sorted(c["short"])[:3]) or "tanpa kode"})' for c in usable or candidates]
        found = ', '.join(listed[:12]) + (f', … ({len(listed) - 12} sheet lain)' if len(listed) > 12 else '')
        if not usable:
            ambiguous = [e for c in candidates for e in c['errors']]
            if ambiguous:
                raise ValidationError(ambiguous[:30])
            names = ', '.join(f'{a.code} {a.name}' for a in assessments)
            raise ValidationError(f'Tidak ada kolom nilai yang cocok dengan asesmen RPS versi {rps.version} ({names}). '
                                  'Beri judul kolom sesuai kode, nama, atau jenis asesmen, atau pakai template nilai.')
        raise ValidationError(f'Tidak ada sheet untuk mata kuliah {course_code}. Sheet yang ditemukan: {found}.')
    # Mata kuliah yang sama bisa muncul di dua sheet (misalnya JK22 dan JK23). Bedakan lewat
    # kolom Semester per baris terhadap semester relatif kelas ini (periode vs tahun angkatan).
    period = getattr(cl, 'period', None)
    cohort = getattr(cl, 'cohort', None)
    expected = imported_semester_for_period(period, getattr(cohort, 'entry_year', None)) if period else None
    for c in pool:
        sem_col = next((i for i, h in enumerate(c['header']) if _norm(h) in ('semester', 'smt')), None)
        c['same_semester'] = 0 if expected is None or sem_col is None else sum(
            1 for row in c['rows'][c['head'] + 1:]
            if len(row) > max(sem_col, c['nim']) and _text(row[c['nim']]) in enrolled
            and _number(row[sem_col]) == expected)
    pool.sort(key=lambda c: (-c['same_semester'], -c['members']))
    if len(pool) > 1 and (pool[0]['same_semester'], pool[0]['members']) == (pool[1]['same_semester'], pool[1]['members']):
        raise ValidationError(f'Lebih dari satu sheet cocok untuk {course_code} '
                              f'({", ".join(c["ws"] for c in pool)}). Unggah berkas yang hanya berisi satu sheet nilai.')
    chosen = pool[0]
    if chosen['siap'] and chosen['siap'] != course_code:
        raise ValidationError(f'Berkas untuk mata kuliah {chosen["siap"]}, sedangkan kelas ini {course_code}.')
    if not chosen['code_ok'] and chosen['short'] and not chosen['siap']:
        raise ValidationError(f'Sheet {chosen["ws"]} tidak menyebut kode mata kuliah {course_code}.')
    errors.extend(chosen['errors'])
    fmt = 'ekspor SIAP' if chosen['siap'] else 'sheet nilai mata kuliah'
    cells, seen, skipped = [], set(), 0
    nim_col, mapping = chosen['nim'], chosen['mapping']
    for n, row in enumerate(chosen['rows'][chosen['head'] + 1:], start=chosen['head'] + 2):
        row = list(row) + [None] * len(chosen['header'])
        nim = _text(row[nim_col])
        if not nim:
            continue
        if nim not in enrolled:
            skipped += 1; continue
        if nim in seen:
            errors.append(f'Sheet {chosen["ws"]} baris {n}: NIM {nim} ditulis dua kali.'); continue
        seen.add(nim)
        for i, a in mapping.items():
            raw = row[i]
            if _text(raw) == '':
                continue
            value = _number(raw)
            if value is None or value < 0 or value > a.max_score:
                errors.append(f'{nim} {a.code}: skor harus 0–{_show(a.max_score)}; tertulis "{_text(raw)}".'); continue
            cells.append((enrolled[nim], a, value))
    missing = [a.code for a in assessments if a not in mapping.values()]
    return cells, {'format': fmt, 'sheet': chosen['ws'], 'dilewati': skipped,
                   'kolom': [(chosen['header'][i], a.code) for i, a in sorted(mapping.items())],
                   'tanpa_kolom': missing, 'diabaikan': chosen['notes']}


@transaction.atomic
def import_score_workbook(user, class_id, data, filename=''):
    """K-12: skor mentah per mahasiswa per asesmen, disimpan sebagai Draft.

    Menerima tiga bentuk berkas: template OBELIKS (sheet Nilai), ekspor SIAP, dan sheet
    mata kuliah dari workbook asesmen. Dua bentuk terakhir dicocokkan lewat judul kolom;
    NIM yang bukan peserta kelas ini dilewati karena satu berkas memuat beberapa kelas.
    """
    cl = ClassSection.objects.select_for_update().select_related('curriculum_course__course').get(pk=class_id)
    actor = require_role(user, ['DOSEN_PENGAMPU'], cl.id)
    rps = verified_rps(cl.id)
    if not rps:
        raise ValidationError('Nilai baru dapat diunggah setelah RPS diverifikasi GPM.')
    wb = _open_workbook(data)
    assessments = list(Assessment.objects.filter(rps=rps, status='Published').order_by('code'))
    enrolled = {e.student.nim: e for e in Enrollment.objects.filter(class_ref=cl).select_related('student')}
    errors = []
    reader = _template_cells if 'Nilai' in wb.sheetnames else _external_cells
    cells, info = reader(wb, cl, rps, assessments, enrolled, errors)
    items = _rubric_items(sorted({a for _, a, _ in cells}, key=lambda a: a.code), errors)
    if errors:
        raise ValidationError(errors[:30] + ([f'… dan {len(errors) - 30} kesalahan lain.'] if len(errors) > 30 else []))
    if not cells:
        raise ValidationError('Tidak ada skor yang diisi untuk peserta kelas ini.')

    created = updated = locked = 0
    for enrollment, a, value in cells:
        score = Score.objects.filter(enrollment=enrollment, assessment=a).order_by('-attempt').first()
        if score and score.status == 'Released':
            locked += 1; continue
        if score is None:
            score = Score(enrollment=enrollment, assessment=a, attempt=1, status='Draft')
            created += 1
        else:
            updated += 1
        score.raw_score = value; score.rubric_score_total = value; score.graded_by = actor
        score.full_clean(); score.save()
        RubricScore.objects.update_or_create(score=score, rubric_item=items[a.id],
                                             defaults={'points': value, 'feedback': f'Diimpor dari {info["format"]}'})
    counts = {'baru': created, 'diperbarui': updated, 'sudah_released': locked, **info}
    audit(actor, 'ImportScores', {}, {'berkas': filename, 'sha256': hashlib.sha256(data).hexdigest(),
                                      'rps_versi': rps.version, 'jumlah': counts}, rps=rps)
    return counts
