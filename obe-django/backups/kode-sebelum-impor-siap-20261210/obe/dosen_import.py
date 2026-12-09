"""Alur Dosen Pengampu lewat Excel: template RPS kelas dan template nilai kelas.

K-07..K-10 diisi lewat satu berkas RPS, K-12 lewat satu berkas nilai. Setiap impor
memeriksa seluruh isi lebih dulu; bila ada satu kesalahan, tidak ada yang disimpan.
Hasil impor selalu berstatus Draft, sehingga Draft berfungsi sebagai pratinjau.
"""
import hashlib
import io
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
from .services import audit, check_rps_complete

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

@transaction.atomic
def import_score_workbook(user, class_id, data, filename=''):
    """K-12: skor mentah per mahasiswa per asesmen, disimpan sebagai Draft."""
    cl = ClassSection.objects.select_for_update().get(pk=class_id)
    actor = require_role(user, ['DOSEN_PENGAMPU'], cl.id)
    rps = verified_rps(cl.id)
    if not rps:
        raise ValidationError('Nilai baru dapat diunggah setelah RPS diverifikasi GPM.')
    wb = _open_workbook(data)
    if 'Nilai' not in wb.sheetnames:
        raise ValidationError('Sheet "Nilai" tidak ditemukan.')
    rows = wb['Nilai'].iter_rows(values_only=True)
    header = [_text(h) for h in (next(rows, None) or [])]
    if not header or header[0].lower() != 'nim':
        raise ValidationError('Sheet "Nilai": kolom pertama di baris 1 harus "nim".')
    assessments = {a.code: a for a in Assessment.objects.filter(rps=rps, status='Published')}
    errors = []
    columns = {}
    for i, code in enumerate(header[1:], start=1):
        if code.lower() == 'nama' or code == '':
            continue
        if code not in assessments:
            errors.append(f'Kolom "{code}" bukan kode asesmen RPS versi {rps.version}.')
        else:
            columns[i] = assessments[code]
    if not columns:
        errors.append('Tidak ada kolom kode asesmen.')
    items = {}
    for a in columns.values():
        rubric = Rubric.objects.filter(assessment=a, status='Published').order_by('-version').first()
        parts = list(RubricItem.objects.filter(rubric=rubric)) if rubric else []
        if len(parts) != 1:
            errors.append(f'Asesmen {a.code} memakai rubrik dengan {len(parts)} kriteria; template nilai hanya untuk rubrik satu kriteria.')
        else:
            items[a.id] = parts[0]
    enrolled = {e.student.nim: e for e in Enrollment.objects.filter(class_ref=cl).select_related('student')}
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
    if errors:
        raise ValidationError(errors[:30] + ([f'… dan {len(errors) - 30} kesalahan lain.'] if len(errors) > 30 else []))
    if not cells:
        raise ValidationError('Tidak ada skor yang diisi.')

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
                                             defaults={'points': value, 'feedback': 'Diimpor dari template nilai'})
    counts = {'baru': created, 'diperbarui': updated, 'sudah_released': locked}
    audit(actor, 'ImportScores', {}, {'berkas': filename, 'sha256': hashlib.sha256(data).hexdigest(),
                                      'rps_versi': rps.version, 'jumlah': counts}, rps=rps)
    return counts
