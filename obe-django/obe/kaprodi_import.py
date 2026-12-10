"""Alur Kaprodi lewat Excel: template "Kerangka kurikulum" (K-01..K-05) dan "Target CPL" (K-06).

Keputusan yang mengikat (docs/iconix/KEPUTUSAN-MVP.md):
- D-12: status langsung sah saat impor (kurikulum Approved, CPL Active, bobot Approved).
- D-14: data yang sudah diimpor tidak diubah; perubahan kerangka = versi baru.
- D-15: Periksa dan Impor memakai fungsi yang sama. Periksa membatalkan transaksinya di akhir,
  sehingga ringkasan keduanya identik.
"""
import hashlib
from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

from .models import *
from .permissions import domain_user, role_programs
from .services import audit
# Helper Excel dipakai ulang tanpa mengubah dosen_import.py.
from .dosen_import import _bytes, _number, _open_workbook, _read_table, _sheet, _show, _text
from .excel_petunjuk import write_guide_sheet

MAX_ERRORS = 30
DEFAULT_POINTS = Decimal('144')

FRAME_SHEETS = {
    'Kurikulum': ['kode', 'versi', 'anggaran_poin'],
    'MataKuliah': ['kode', 'nama', 'sks', 'semester'],
    'CPL': ['kode', 'pernyataan'],
    # Nama sheet dan kolom mengikuti tabel obe_course_cpl_map (contribution, rationale).
    'Pemetaan_CPL': ['kode_mk', 'kode_cpl', 'kontribusi', 'alasan'],
}
MAP_SHEET = 'Pemetaan_CPL'
# Kolom opsional di sheet Kurikulum (AR-27): angkatan yang langsung ditautkan saat impor.
COHORT_COLUMN = 'angkatan'
# Berkas lama (sebelum 10 Des 2026) memakai sheet Bobot; tetap diterima.
LEGACY_MAP_SHEET, LEGACY_MAP_COLUMNS = 'Bobot', ['kode_mk', 'kode_cpl', 'bobot', 'alasan']
TARGET_COLUMNS = ['kode_cpl', 'periode', 'ambang', 'target']

FRAME_GUIDE = [
    'Satu berkas untuk kerangka kurikulum, target CPL, dan angkatan.',
    '',
    'CARA MENGISI',
    '1. Isi sheet Kurikulum, MataKuliah, CPL, Pemetaan_CPL, dan Target. Judul kolom di baris pertama jangan diubah.',
    '2. Kolom kode di Pemetaan_CPL dan Target dipilih dari daftar (dropdown). Angka dibatasi sesuai aturan di bawah.',
    '3. Di aplikasi: Kurikulum → Impor kerangka kurikulum → pilih berkas → Periksa (tanpa menyimpan) → Impor.',
    '',
    'ATURAN PER SHEET',
    'Kurikulum: tepat satu baris. kode wajib; versi bilangan bulat mulai 1; anggaran_poin lebih dari 0 (kosong = 144).',
    '   angkatan (boleh kosong): tahun masuk angkatan yang memakai kurikulum ini, pisahkan dengan titik koma (2028;2029).',
    '   Angkatan langsung ditautkan saat impor. Angkatan lain bisa ditautkan nanti lewat tombol di detail kurikulum.',
    'MataKuliah: kode unik; nama wajib; sks bilangan bulat lebih dari 0; semester 1 sampai 8.',
    '   Kode mata kuliah yang sudah terdaftar di program studi dipakai ulang, asalkan nama dan SKS-nya sama.',
    'CPL: kode unik; pernyataan wajib.',
    'Pemetaan_CPL: kode_mk dari sheet MataKuliah dan kode_cpl dari sheet CPL (pilih dari daftar).',
    '   kontribusi angka lebih dari 0 dan paling besar 1; alasan wajib; satu pasangan mata kuliah–CPL hanya sekali.',
    'Target: ambang = nilai minimal seorang mahasiswa; target = % mahasiswa yang mencapai ambang. Keduanya 0 sampai 100.',
    '   kode_cpl dari sheet CPL; periode dipilih dari daftar. Baris dengan periode kosong dilewati.',
    '   Satu CPL hanya punya satu target per periode.',
    'Daftar_Periode: rujukan pilihan periode. Tidak dibaca saat impor, sama seperti sheet Petunjuk ini.',
    '',
    'SETELAH DIIMPOR',
    '- Kurikulum langsung sah dan tidak bisa diubah. Perubahan dilakukan dengan versi baru (kode sama, versi dinaikkan).',
    '- CPL yang belum punya baris Pemetaan_CPL tetap boleh diimpor, tetapi akan muncul peringatan.',
    '- Target yang sudah ada bisa diubah di web (Edit target); '
    'target untuk periode baru diunggah lewat Impor target di halaman detail kurikulum.',
]

TARGET_GUIDE = [
    'Template target CPL. Isi kolom periode pada sheet Target untuk CPL yang ingin ditetapkan.',
    'Baris dengan periode kosong dilewati. ambang dan target angka 0 sampai 100.',
    'Satu CPL hanya punya satu target per periode. Target yang sudah ada tidak bisa diubah.',
    'Tekan Periksa untuk memeriksa berkas tanpa menyimpan apa pun. Tekan Impor untuk menyimpan.',
    '',
    'Kode periode yang sah (tulis persis seperti ini):',
]


# ---------------------------------------------------------------- utilitas

def _integer(value):
    number = _number(value)
    if number is None or number != number.to_integral_value():
        return None
    return int(number)


def _too_precise(number):
    return -number.as_tuple().exponent > 8


def _reject(errors):
    raise ValidationError(errors[:MAX_ERRORS] + (
        [f'… dan {len(errors) - MAX_ERRORS} kesalahan lain.'] if len(errors) > MAX_ERRORS else []))


def _save(obj):
    obj.full_clean()
    obj.save()
    return obj


def _require_kaprodi(user, program_id):
    actor = domain_user(user)
    if user.is_superuser:
        return actor
    if program_id not in set(role_programs(user, ['KAPRODI'])):
        raise PermissionDenied
    return actor


def latest_cpls(curriculum):
    """CPL kurikulum: versi terbaru per kode."""
    chosen = {}
    for cpl in Cpl.objects.filter(curriculum=curriculum).order_by('code', '-version'):
        chosen.setdefault(cpl.code, cpl)
    return [chosen[code] for code in sorted(chosen)]


def formula_for(program_id, period):
    """R-18: kebijakan formula program yang berlaku paling akhir pada awal periode."""
    return (FormulaPolicy.objects.filter(program_id=program_id, effective_from__lte=period.starts_on)
            .order_by('-effective_from', '-version').first())


def _guide(wb, title, lines):
    """Sheet Petunjuk (dipakai juga oleh template Data Akademik dan hasil konversi workbook)."""
    return write_guide_sheet(wb, title, lines)


# ---------------------------------------------------------------- template

def build_curriculum_template():
    """Template kerangka kosong dengan dua baris contoh dummy (bukan data nyata)."""
    wb = Workbook()
    _guide(wb, 'Kerangka kurikulum · OBELIKS', FRAME_GUIDE)
    _sheet(wb, 'Kurikulum', FRAME_SHEETS['Kurikulum'] + [COHORT_COLUMN], [['KUR-CONTOH', 1, 144, None]], [18, 10, 16, 16])
    _sheet(wb, 'MataKuliah', FRAME_SHEETS['MataKuliah'], [
        ['CTH101', 'Contoh Pemrograman', 3, 1],
        ['CTH102', 'Contoh Basis Data', 3, 2],
    ], [12, 36, 8, 10])
    _sheet(wb, 'CPL', FRAME_SHEETS['CPL'], [
        ['CPL-01', 'Menganalisis kebutuhan dan data'],
        ['CPL-02', 'Merancang solusi perangkat lunak'],
    ], [12, 70])
    _sheet(wb, MAP_SHEET, FRAME_SHEETS[MAP_SHEET], [
        ['CTH101', 'CPL-01', 0.10, 'Contoh alasan'],
        ['CTH102', 'CPL-02', 0.20, 'Contoh alasan'],
    ], [12, 12, 12, 50])
    today = timezone.localdate()
    periods = list(Period.objects.order_by('starts_on'))
    current = next((p for p in periods if p.starts_on <= today <= p.ends_on), periods[-1] if periods else None)
    period_code = current.code if current else None
    _sheet(wb, 'Target', TARGET_COLUMNS, [['CPL-01', period_code, 70, 75], ['CPL-02', period_code, 70, 75]],
           [12, 22, 10, 10])
    _sheet(wb, 'Daftar_Periode', ['periode'], [[p.code] for p in periods], [22])
    _frame_dropdowns(wb, len(periods))
    return _bytes(wb)


def _frame_dropdowns(wb, period_count):
    """Pilihan (dropdown) untuk kolom kode agar isinya merujuk sheet lain, bukan diketik bebas."""
    def add(ws, column, source, message):
        dv = DataValidation(type='list', formula1=source, allow_blank=True, showErrorMessage=True,
                            errorTitle='Pilih dari daftar', error=message)
        ws.add_data_validation(dv)
        dv.add(f'{column}2:{column}500')
    add(wb[MAP_SHEET], 'A', '=MataKuliah!$A$2:$A$500', 'kode_mk harus ada di sheet MataKuliah.')
    add(wb[MAP_SHEET], 'B', '=CPL!$A$2:$A$200', 'kode_cpl harus ada di sheet CPL.')
    add(wb['Target'], 'A', '=CPL!$A$2:$A$200', 'kode_cpl harus ada di sheet CPL.')
    if period_count:
        add(wb['Target'], 'B', f'=Daftar_Periode!$A$2:$A${period_count + 1}', 'Pilih periode dari sheet Daftar_Periode.')

    def number(ws, column, kind, low, high, message):
        dv = DataValidation(type=kind, operator='between', formula1=str(low), formula2=str(high), allow_blank=True,
                            showErrorMessage=True, errorTitle='Angka tidak sah', error=message)
        ws.add_data_validation(dv)
        dv.add(f'{column}2:{column}500')
    number(wb['Kurikulum'], 'B', 'whole', 1, 1000, 'versi harus bilangan bulat 1 atau lebih.')
    number(wb['Kurikulum'], 'C', 'decimal', 0, 1000, 'anggaran_poin harus angka lebih dari 0.')
    number(wb['MataKuliah'], 'C', 'whole', 1, 40, 'sks harus bilangan bulat lebih dari 0.')
    number(wb['MataKuliah'], 'D', 'whole', 1, 8, 'semester harus 1 sampai 8.')
    number(wb[MAP_SHEET], 'C', 'decimal', 0, 1, 'kontribusi harus angka lebih dari 0 dan paling besar 1.')
    number(wb['Target'], 'C', 'decimal', 0, 100, 'ambang harus angka 0 sampai 100.')
    number(wb['Target'], 'D', 'decimal', 0, 100, 'target harus angka 0 sampai 100.')


def build_target_template(curriculum):
    """Satu baris per CPL kurikulum; ambang dan target diisi awal dari kebijakan formula program."""
    policy = (FormulaPolicy.objects.filter(program_id=curriculum.program_id)
              .order_by('-effective_from', '-version').first())
    threshold = policy.threshold if policy else None
    target = policy.target_percent if policy else None
    wb = Workbook()
    periods = list(Period.objects.order_by('starts_on').values_list('code', flat=True))
    _guide(wb, f'Target CPL · kurikulum {curriculum.code} versi {curriculum.version}',
           TARGET_GUIDE + [f'   {code}' for code in periods])
    _sheet(wb, 'Target', TARGET_COLUMNS,
           [[cpl.code, None, threshold, target] for cpl in latest_cpls(curriculum)], [12, 22, 10, 10])
    return _bytes(wb)


# ---------------------------------------------------------------- kerangka (K-01..K-05)

def _cohort_years(wb, row_number, errors):
    """Baca kolom opsional angkatan pada baris data sheet Kurikulum. Berkas tanpa kolom ini tetap diterima."""
    rows = list(wb['Kurikulum'].iter_rows(min_row=1, max_row=row_number, values_only=True))
    header = [_text(h).lower() for h in (rows[0] if rows else [])]
    if COHORT_COLUMN not in header:
        return []
    raw = _text((list(rows[-1]) + [None] * len(header))[header.index(COHORT_COLUMN)])
    years = []
    for part in [p.strip() for p in raw.replace(',', ';').split(';') if p.strip()]:
        year = _integer(part)
        if year is None or not 1900 <= year <= 9999:
            errors.append(f'Sheet Kurikulum baris {row_number}: angkatan "{part}" harus tahun, misalnya 2028.')
        elif year not in years:
            years.append(year)
    return years


def _parse_frame(wb, program, errors):
    sheets = dict(FRAME_SHEETS)
    map_sheet, value_column = MAP_SHEET, 'kontribusi'
    if MAP_SHEET not in wb.sheetnames and LEGACY_MAP_SHEET in wb.sheetnames:
        del sheets[MAP_SHEET]
        sheets[LEGACY_MAP_SHEET] = LEGACY_MAP_COLUMNS
        map_sheet, value_column = LEGACY_MAP_SHEET, 'bobot'
    tables = {name: _read_table(wb, name, cols, errors) for name, cols in sheets.items()}
    if errors:
        return None
    parsed = {'courses': {}, 'cpls': {}, 'weights': []}

    # K-01 Kurikulum
    rows = tables['Kurikulum']
    if len(rows) != 1:
        errors.append(f'Sheet Kurikulum: harus tepat satu baris data; sekarang {len(rows)}.')
    for n, r in rows[:1]:
        code = _text(r['kode'])
        version = _integer(r['versi'])
        points = _number(r['anggaran_poin']) if _text(r['anggaran_poin']) else DEFAULT_POINTS
        if not code:
            errors.append(f'Sheet Kurikulum baris {n}: kode wajib diisi.')
        if version is None or version < 1:
            errors.append(f'Sheet Kurikulum baris {n}: versi harus bilangan bulat 1 atau lebih.')
        if points is None or points <= 0 or _too_precise(points):
            errors.append(f'Sheet Kurikulum baris {n}: anggaran_poin harus angka lebih dari 0.')
        if code and version and version >= 1 and Curriculum.objects.filter(
                program=program, code=code, version=version).exists():
            errors.append(f'Sheet Kurikulum baris {n}: kode {code} versi {version} sudah dipakai. '
                          'Perubahan dilakukan dengan versi baru.')
        parsed.update(code=code, version=version, points=points, cohorts=_cohort_years(wb, n, errors), cohort_row=n)

    # K-02 + K-03 MataKuliah
    if not tables['MataKuliah']:
        errors.append('Sheet MataKuliah: minimal satu baris data.')
    for n, r in tables['MataKuliah']:
        code, name = _text(r['kode']), _text(r['nama'])
        credits, semester = _integer(r['sks']), _integer(r['semester'])
        where = f'Sheet MataKuliah baris {n}'
        if not code:
            errors.append(f'{where}: kode wajib diisi.')
            continue
        if code in parsed['courses']:
            errors.append(f'{where}: kode {code} ganda di berkas.')
            continue
        if not name:
            errors.append(f'{where}: nama wajib diisi.')
        if credits is None or credits <= 0:
            errors.append(f'{where}: sks harus bilangan bulat lebih dari 0.')
        if semester is None or not 1 <= semester <= 8:
            errors.append(f'{where}: semester harus bilangan bulat 1 sampai 8.')
        existing = Course.objects.filter(program=program, code=code).first()
        if existing and name and credits and (
                existing.name.strip().casefold() != name.casefold() or existing.credits != credits):
            errors.append(f'{where}: kode {code} sudah terdaftar sebagai "{existing.name}", '
                          f'{existing.credits} SKS. Nama dan SKS harus sama dengan yang terdaftar.')
        parsed['courses'][code] = {'name': name, 'credits': credits, 'semester': semester, 'existing': existing}

    # K-04 CPL
    if not tables['CPL']:
        errors.append('Sheet CPL: minimal satu baris data.')
    for n, r in tables['CPL']:
        code, statement = _text(r['kode']), _text(r['pernyataan'])
        where = f'Sheet CPL baris {n}'
        if not code:
            errors.append(f'{where}: kode wajib diisi.')
            continue
        if code in parsed['cpls']:
            errors.append(f'{where}: kode {code} ganda di berkas.')
            continue
        if not statement:
            errors.append(f'{where}: pernyataan wajib diisi.')
        parsed['cpls'][code] = statement

    # K-05 Pemetaan CPL (obe_course_cpl_map)
    pairs = set()
    for n, r in tables[map_sheet]:
        course, cpl = _text(r['kode_mk']), _text(r['kode_cpl'])
        value, rationale = _number(r[value_column]), _text(r['alasan'])
        where = f'Sheet {map_sheet} baris {n}'
        ok = True
        if course not in parsed['courses']:
            errors.append(f'{where}: kode_mk "{course}" tidak ada di sheet MataKuliah.')
            ok = False
        if cpl not in parsed['cpls']:
            errors.append(f'{where}: kode_cpl "{cpl}" tidak ada di sheet CPL.')
            ok = False
        if value is None or value <= 0 or value > 1 or _too_precise(value):
            errors.append(f'{where}: {value_column} harus angka lebih dari 0 dan paling besar 1.')
            ok = False
        if not rationale:
            errors.append(f'{where}: alasan wajib diisi.')
            ok = False
        if (course, cpl) in pairs:
            errors.append(f'{where}: pasangan {course}–{cpl} ganda di berkas.')
            ok = False
        pairs.add((course, cpl))
        if ok:
            parsed['weights'].append({'course': course, 'cpl': cpl, 'value': value, 'rationale': rationale})
    return parsed


@transaction.atomic
def import_curriculum_workbook(user, program_id, data, filename='', terapkan=False):
    """K-01..K-05 dari satu berkas. terapkan=False berarti Periksa: semua dikerjakan lalu dibatalkan."""
    program = Program.objects.filter(pk=program_id).first()
    if program is None:
        raise ValidationError('Pilih program studi.')
    actor = _require_kaprodi(user, program.pk)
    errors = []
    wb = _open_workbook(data)
    parsed = _parse_frame(wb, program, errors)
    targets = []
    # K-06 dalam berkas yang sama (bimbingan 10 Des 2026: Excel Kaprodi cukup satu).
    if parsed is not None and 'Target' in wb.sheetnames:
        rows = _read_table(wb, 'Target', TARGET_COLUMNS, errors)
        targets, _ = _target_items(rows, {code: code for code in parsed['cpls']},
                                   lambda code: f'kode_cpl "{code}" tidak ada di sheet CPL.', program.pk, errors)
    if errors:
        _reject(errors)

    now = timezone.now()
    curriculum = _save(Curriculum(program=program, code=parsed['code'], version=parsed['version'],
                                  total_points=parsed['points'], status='Approved', owner=actor,
                                  approved_at=now))
    placed, new_courses, reused = {}, 0, 0
    for code, c in parsed['courses'].items():
        course = c['existing']
        if course is None:
            course = _save(Course(program=program, code=code, name=c['name'], credits=c['credits']))
            new_courses += 1
        else:
            reused += 1
        placed[code] = _save(CurriculumCourse(curriculum=curriculum, course=course, semester=c['semester']))
    cpls = {code: _save(Cpl(curriculum=curriculum, code=code, statement=statement, version=1,
                            status='Active', owner=actor))
            for code, statement in parsed['cpls'].items()}
    for w in parsed['weights']:
        _save(CourseCplMap(curriculum_course=placed[w['course']], cpl=cpls[w['cpl']], contribution=w['value'],
                           version=1, status='Approved', rationale=w['rationale']))

    for item in targets:
        _save(OutcomeTarget(cpl=cpls[item['code']], period=item['period'], formula=item['formula'],
                            threshold=item['threshold'], target_percent=item['target'], set_by=actor, set_at=now))

    # AR-27: angkatan dari kolom Excel langsung ditautkan; aturannya sama dengan tombol Tautkan angkatan.
    from .kaprodi_edit import link_cohort
    linked = []
    for year in parsed.get('cohorts', []):
        try:
            link_cohort(user, curriculum.pk, year)
        except ValidationError as exc:
            _reject([f'Sheet Kurikulum baris {parsed.get("cohort_row", 2)}, angkatan {year}: {" ".join(exc.messages)}'])
        linked.append(year)

    measured = {w['cpl'] for w in parsed['weights']}
    warnings = [f'{code} belum diukur mata kuliah mana pun.' for code in parsed['cpls'] if code not in measured]
    counts = {'mata_kuliah': len(placed), 'mata_kuliah_baru': new_courses, 'mata_kuliah_dipakai_ulang': reused,
              'cpl': len(cpls), 'bobot': len(parsed['weights']), 'target': len(targets), 'angkatan': linked}
    audit(actor, 'ImportKerangkaKurikulum', None,
          {'kode': curriculum.code, 'versi': curriculum.version, 'berkas': filename,
           'sha256': hashlib.sha256(data).hexdigest(), 'jumlah': counts, 'peringatan': warnings},
          curriculum=curriculum)
    summary = {'curriculum': curriculum, 'code': curriculum.code, 'version': curriculum.version,
               'counts': counts, 'warnings': warnings, 'applied': terapkan}
    if not terapkan:
        transaction.set_rollback(True)
        summary['curriculum'] = None
    return summary


# ---------------------------------------------------------------- target (K-06)

def _period_key(text):
    return ' '.join(text.split()).casefold()


def _target_items(rows, cpl_lookup, unknown_cpl, program_id, errors, existing=None):
    """Periksa baris sheet Target. cpl_lookup: kode -> CPL (atau kode itu sendiri bila CPL belum dibuat)."""
    periods = {_period_key(p.code): p for p in Period.objects.all()}
    seen, items, filled = set(), [], 0
    for n, r in rows:
        period_text = _text(r['periode'])
        if not period_text:
            continue
        filled += 1
        where = f'Sheet Target baris {n}'
        code = _text(r['kode_cpl'])
        threshold, target = _number(r['ambang']), _number(r['target'])
        cpl = cpl_lookup.get(code)
        period = periods.get(_period_key(period_text))
        ok = True
        if cpl is None:
            errors.append(f'{where}: {unknown_cpl(code)}')
            ok = False
        if period is None:
            errors.append(f'{where}: periode "{period_text}" tidak dikenal. Lihat daftar di sheet Petunjuk.')
            ok = False
        for label, value in (('ambang', threshold), ('target', target)):
            if value is None or not Decimal(0) <= value <= Decimal(100) or _too_precise(value):
                errors.append(f'{where}: {label} harus angka 0 sampai 100.')
                ok = False
        if not ok:
            continue
        if (code, period.pk) in seen:
            errors.append(f'{where}: {code} pada {period.code} ganda di berkas.')
            continue
        seen.add((code, period.pk))
        if existing and existing(cpl, period):
            errors.append(f'{where}: {code} pada {period.code} sudah punya target. Target yang sudah ada tidak diubah.')
            continue
        formula = formula_for(program_id, period)
        if formula is None:
            errors.append(f'{where}: belum ada kebijakan formula program yang berlaku pada {period.code}.')
            continue
        items.append({'cpl': cpl, 'code': code, 'period': period, 'formula': formula,
                      'threshold': threshold, 'target': target})
    return items, filled


@transaction.atomic
def import_target_workbook(user, curriculum_id, data, filename='', terapkan=False):
    """K-06: ambang dan target per CPL per periode. Target yang sudah ada tidak ditimpa."""
    curriculum = Curriculum.objects.select_related('program').get(pk=curriculum_id)
    actor = _require_kaprodi(user, curriculum.program_id)
    errors = []
    rows = _read_table(_open_workbook(data), 'Target', TARGET_COLUMNS, errors)
    if errors:
        _reject(errors)
    cpls = {cpl.code: cpl for cpl in latest_cpls(curriculum)}
    items, filled = _target_items(
        rows, cpls, lambda code: f'kode_cpl "{code}" bukan CPL kurikulum {curriculum.code} versi {curriculum.version}.',
        curriculum.program_id, errors,
        existing=lambda cpl, period: OutcomeTarget.objects.filter(cpl=cpl, period=period).exists())
    if not filled and not errors:
        errors.append('Tidak ada target yang diisi. Isi kolom periode pada baris CPL yang ingin ditetapkan.')
    if errors:
        _reject(errors)

    now = timezone.now()
    for item in items:
        _save(OutcomeTarget(cpl=item['cpl'], period=item['period'], formula=item['formula'],
                            threshold=item['threshold'], target_percent=item['target'],
                            set_by=actor, set_at=now))
    # AuditLog hanya boleh menunjuk satu acuan (audit_log_check_0), jadi formula dicatat di snapshot.
    audit(actor, 'ImportTargetCpl', None,
          {'berkas': filename, 'sha256': hashlib.sha256(data).hexdigest(), 'jumlah': len(items),
           'formula': sorted({item['formula'].pk for item in items}),
           'target': [{'cpl': i['cpl'].code, 'periode': i['period'].code, 'ambang': _show(i['threshold']),
                       'target': _show(i['target'])} for i in items]},
          curriculum=curriculum)
    summary = {'count': len(items), 'periods': sorted({i['period'].code for i in items}), 'applied': terapkan}
    if not terapkan:
        transaction.set_rollback(True)
    return summary
