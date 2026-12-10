"""Data akademik kelas (dulu "data dasar") lewat Excel (BPMN T06): mahasiswa, kelas, pengampu, peserta, perwalian.

Dijalankan Kaprodi (sementara menggantikan Bagian Akademik, asumsi A-01) dari halaman detail
kurikulum, sehingga data akademik tidak lagi diisi lewat Django Admin.

Aturan:
- Hanya menambah. Baris yang sudah ada dan sama dilewati; data lama tidak diubah atau dihapus.
- Periksa dan Impor memakai fungsi yang sama; Periksa membatalkan transaksinya di akhir.
- Dosen dan wali dikenali lewat email akun yang sudah punya peran di program studi ini.
  Akun dan peran tidak dibuat di sini.
- Mahasiswa baru dibuat sebagai identitas akademik (tanpa akun login).
"""
import hashlib
from datetime import date, datetime

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from openpyxl import Workbook

from .dosen_import import _bytes, _open_workbook, _read_table, _sheet, _text
from .kaprodi_import import _guide, _integer, _period_key, _reject, _require_kaprodi, _save
from .models import *
from .services import audit

BASIC_SHEETS = {
    'Mahasiswa': ['nim', 'nama', 'email', 'angkatan'],
    'Kelas': ['kode_kelas', 'kode_mk', 'periode', 'angkatan'],
    'Pengampu': ['kode_kelas', 'email_dosen'],
    'Peserta': ['kode_kelas', 'nim'],
    'Perwalian': ['nim', 'email_wali', 'mulai', 'selesai'],
}

BASIC_GUIDE = [
    'Data akademik kelas: mahasiswa, kelas, pengampu, peserta, dan perwalian (diasumsikan berasal dari SIAP).',
    '',
    'CARA MENGISI',
    '1. Isi sheet yang diperlukan saja; sheet boleh dibiarkan tanpa baris. Judul kolom di baris pertama jangan diubah.',
    '2. Salin kode, periode, dan email dari sheet Daftar_* supaya ejaannya persis sama.',
    '3. Di aplikasi: detail kurikulum → Data Akademik → pilih berkas → Periksa (tanpa menyimpan) → Impor.',
    '',
    'ATURAN PER SHEET',
    'Mahasiswa: nim unik; nama wajib; email unik; angkatan harus tertaut ke kurikulum ini (lihat Daftar_Angkatan).',
    '   NIM yang sudah terdaftar dipakai ulang tanpa diubah.',
    'Kelas: kode_kelas unik; kode_mk dari Daftar_MK; periode persis seperti Daftar_Periode; angkatan dari Daftar_Angkatan.',
    'Pengampu: kode_kelas dari sheet Kelas atau kelas yang sudah ada; email_dosen akun berperan Dosen Pengampu (Daftar_Dosen).',
    'Peserta: kode_kelas seperti di atas; nim dari sheet Mahasiswa atau mahasiswa yang sudah terdaftar di program studi.',
    'Perwalian: nim seperti di atas; email_wali akun berperan Dosen Wali; mulai tanggal wajib; selesai boleh kosong.',
    '',
    'SETELAH DIIMPOR',
    '- Data yang sudah ada dan sama dilewati. Tidak ada data yang diubah atau dihapus.',
    '- Sheet Petunjuk dan sheet Daftar_* hanya rujukan dan tidak dibaca saat impor.',
]


def _date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = _text(value)
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return False


def _staff(program, role_code):
    users = (AppUser.objects.filter(id__in=UserRole.objects.filter(program=program, role__code=role_code)
                                    .values('user_id')).order_by('name'))
    return {u.email.casefold(): u for u in users}


def build_basic_template(curriculum):
    program = curriculum.program
    wb = Workbook()
    _guide(wb, f'Data akademik kelas · kurikulum {curriculum.code} versi {curriculum.version}', BASIC_GUIDE)
    _sheet(wb, 'Mahasiswa', BASIC_SHEETS['Mahasiswa'], [], [14, 32, 32, 10])
    _sheet(wb, 'Kelas', BASIC_SHEETS['Kelas'], [], [18, 12, 20, 10])
    _sheet(wb, 'Pengampu', BASIC_SHEETS['Pengampu'], [], [18, 32])
    _sheet(wb, 'Peserta', BASIC_SHEETS['Peserta'], [], [18, 14])
    _sheet(wb, 'Perwalian', BASIC_SHEETS['Perwalian'], [], [14, 32, 12, 12])
    _sheet(wb, 'Daftar_MK', ['kode_mk', 'nama', 'semester'],
           [[cc.course.code, cc.course.name, cc.semester] for cc in
            CurriculumCourse.objects.filter(curriculum=curriculum).select_related('course')
            .order_by('semester', 'course__code')], [12, 40, 10])
    _sheet(wb, 'Daftar_Periode', ['periode', 'mulai', 'selesai'],
           [[p.code, p.starts_on, p.ends_on] for p in Period.objects.order_by('starts_on')], [20, 12, 12])
    _sheet(wb, 'Daftar_Angkatan', ['angkatan'],
           [[c.entry_year] for c in Cohort.objects.filter(curriculum=curriculum).order_by('entry_year')], [10])
    dosen = [[u.email, u.name, 'Dosen Pengampu'] for u in _staff(program, 'DOSEN_PENGAMPU').values()]
    wali = [[u.email, u.name, 'Dosen Wali'] for u in _staff(program, 'DOSEN_WALI').values()]
    _sheet(wb, 'Daftar_Dosen', ['email', 'nama', 'peran'], dosen + wali, [32, 30, 16])
    return _bytes(wb)


def _parse(wb, curriculum, errors):
    tables = {name: _read_table(wb, name, cols, errors) for name, cols in BASIC_SHEETS.items()}
    if errors:
        return None
    program = curriculum.program
    cohorts = {c.entry_year: c for c in Cohort.objects.filter(curriculum=curriculum)}
    placed = {cc.course.code: cc for cc in CurriculumCourse.objects.filter(curriculum=curriculum).select_related('course')}
    periods = {_period_key(p.code): p for p in Period.objects.all()}
    teachers, advisors = _staff(program, 'DOSEN_PENGAMPU'), _staff(program, 'DOSEN_WALI')
    existing_classes = {}
    for cl in ClassSection.objects.filter(curriculum_course__curriculum=curriculum).select_related(
            'curriculum_course__course', 'period', 'cohort'):
        existing_classes.setdefault(cl.code, []).append(cl)

    def cohort_of(value, where):
        year = _integer(value)
        if year is None or year not in cohorts:
            errors.append(f'{where}: angkatan "{_text(value)}" belum tertaut ke kurikulum ini. Tautkan angkatan lebih dulu.')
            return None
        return cohorts[year]

    # Mahasiswa
    students, emails = {}, set()
    for n, r in tables['Mahasiswa']:
        where = f'Sheet Mahasiswa baris {n}'
        nim, name, email = _text(r['nim']), _text(r['nama']), _text(r['email'])
        if not nim:
            errors.append(f'{where}: nim wajib diisi.'); continue
        if nim in students:
            errors.append(f'{where}: nim {nim} ganda di berkas.'); continue
        cohort = cohort_of(r['angkatan'], where)
        existing = Student.objects.filter(nim=nim).select_related('cohort', 'user').first()
        if existing:
            if existing.cohort.program_id != program.pk:
                errors.append(f'{where}: nim {nim} terdaftar di program studi lain.')
            elif cohort and existing.cohort_id != cohort.pk:
                errors.append(f'{where}: nim {nim} sudah terdaftar pada angkatan {existing.cohort.entry_year}.')
            students[nim] = {'existing': existing}
            continue
        if not name:
            errors.append(f'{where}: nama wajib diisi.')
        if not email or '@' not in email:
            errors.append(f'{where}: email wajib diisi dengan alamat yang sah.')
        elif email.casefold() in emails or AppUser.objects.filter(email__iexact=email).exists():
            errors.append(f'{where}: email {email} sudah dipakai.')
        emails.add(email.casefold())
        students[nim] = {'existing': None, 'name': name, 'email': email, 'cohort': cohort}

    def student_known(nim, where):
        if nim in students:
            return True
        if Student.objects.filter(nim=nim, cohort__program=program).exists():
            return True
        errors.append(f'{where}: nim "{nim}" belum terdaftar. Tambahkan di sheet Mahasiswa.')
        return False

    # Kelas
    classes = {}
    for n, r in tables['Kelas']:
        where = f'Sheet Kelas baris {n}'
        code, mk = _text(r['kode_kelas']), _text(r['kode_mk'])
        if not code:
            errors.append(f'{where}: kode_kelas wajib diisi.'); continue
        if code in classes:
            errors.append(f'{where}: kode_kelas {code} ganda di berkas.'); continue
        cc = placed.get(mk)
        if cc is None:
            errors.append(f'{where}: kode_mk "{mk}" bukan mata kuliah kurikulum ini (lihat Daftar_MK).')
        period = periods.get(_period_key(_text(r['periode'])))
        if period is None:
            errors.append(f'{where}: periode "{_text(r["periode"])}" tidak dikenal (lihat Daftar_Periode).')
        cohort = cohort_of(r['angkatan'], where)
        same = [cl for cl in existing_classes.get(code, [])]
        if same and cc and period:
            match = [cl for cl in same if cl.curriculum_course_id == cc.pk and cl.period_id == period.pk]
            if not match:
                errors.append(f'{where}: kode_kelas {code} sudah dipakai untuk mata kuliah atau periode lain.')
            elif cohort and match[0].cohort_id != cohort.pk:
                errors.append(f'{where}: kelas {code} sudah ada untuk angkatan {match[0].cohort.entry_year}.')
            classes[code] = {'existing': match[0] if match else None}
            continue
        classes[code] = {'existing': None, 'cc': cc, 'period': period, 'cohort': cohort}

    def class_known(code, where):
        if code in classes:
            return True
        found = existing_classes.get(code, [])
        if len(found) == 1:
            classes[code] = {'existing': found[0], 'ref': True}
            return True
        errors.append(f'{where}: kode_kelas "{code}" ' + ('ambigu; tulis kelas di sheet Kelas.' if found
                      else 'tidak ada di sheet Kelas maupun di kurikulum ini.'))
        return False

    teaching, seen = [], set()
    for n, r in tables['Pengampu']:
        where = f'Sheet Pengampu baris {n}'
        code, email = _text(r['kode_kelas']), _text(r['email_dosen'])
        ok = class_known(code, where)
        user = teachers.get(email.casefold())
        if user is None:
            errors.append(f'{where}: email "{email}" bukan akun Dosen Pengampu program studi ini (lihat Daftar_Dosen).')
        if (code, email.casefold()) in seen:
            errors.append(f'{where}: pasangan {code}–{email} ganda di berkas.')
        seen.add((code, email.casefold()))
        if ok and user:
            teaching.append((code, user))

    enrolment, seen = [], set()
    for n, r in tables['Peserta']:
        where = f'Sheet Peserta baris {n}'
        code, nim = _text(r['kode_kelas']), _text(r['nim'])
        ok = class_known(code, where) & student_known(nim, where)
        if (code, nim) in seen:
            errors.append(f'{where}: pasangan {code}–{nim} ganda di berkas.')
        seen.add((code, nim))
        if ok:
            enrolment.append((code, nim))

    advising, seen = [], set()
    for n, r in tables['Perwalian']:
        where = f'Sheet Perwalian baris {n}'
        nim, email = _text(r['nim']), _text(r['email_wali'])
        ok = student_known(nim, where)
        user = advisors.get(email.casefold())
        if user is None:
            errors.append(f'{where}: email "{email}" bukan akun Dosen Wali program studi ini (lihat Daftar_Dosen).')
        start, end = _date(r['mulai']), _date(r['selesai'])
        if not start:
            errors.append(f'{where}: mulai wajib berupa tanggal (contoh 2026-08-01).')
        if end is False or (end and start and end < start):
            errors.append(f'{where}: selesai harus tanggal yang sama atau setelah mulai, atau dikosongkan.')
        if (nim, start) in seen:
            errors.append(f'{where}: perwalian {nim} mulai {start} ganda di berkas.')
        seen.add((nim, start))
        if ok and user and start and end is not False:
            advising.append((nim, user, start, end))

    return {'students': students, 'classes': classes, 'teaching': teaching,
            'enrolment': enrolment, 'advising': advising}


@transaction.atomic
def import_basic_workbook(user, curriculum_id, data, filename='', terapkan=False):
    """T06 dari satu berkas. terapkan=False berarti Periksa: semua dikerjakan lalu dibatalkan."""
    curriculum = Curriculum.objects.select_related('program').select_for_update().get(pk=curriculum_id)
    actor = _require_kaprodi(user, curriculum.program_id)
    errors = []
    parsed = _parse(_open_workbook(data), curriculum, errors)
    if errors:
        _reject(errors)
    if not any(parsed[k] for k in parsed):
        _reject(['Tidak ada baris yang diisi.'])

    counts = {key: {'baru': 0, 'sudah_ada': 0} for key in ('mahasiswa', 'kelas', 'pengampu', 'peserta', 'perwalian')}
    students = {}
    for nim, s in parsed['students'].items():
        if s['existing']:
            students[nim] = s['existing']; counts['mahasiswa']['sudah_ada'] += 1; continue
        account = _save(AppUser(name=s['name'], email=s['email'], status='Active'))
        students[nim] = _save(Student(user=account, cohort=s['cohort'], nim=nim, status='Active'))
        counts['mahasiswa']['baru'] += 1

    def student(nim):
        if nim not in students:
            students[nim] = Student.objects.get(nim=nim, cohort__program=curriculum.program)
        return students[nim]

    classes = {}
    for code, c in parsed['classes'].items():
        if c['existing']:
            classes[code] = c['existing']
            continue
        classes[code] = _save(ClassSection(curriculum_course=c['cc'], cohort=c['cohort'], period=c['period'],
                                           code=code, delivery_type='Regular', status='Active'))
        counts['kelas']['baru'] += 1
    counts['kelas']['sudah_ada'] = sum(1 for c in parsed['classes'].values() if c['existing'] and not c.get('ref'))

    for code, teacher in parsed['teaching']:
        _, created = TeachingAssignment.objects.get_or_create(class_ref=classes[code], user=teacher,
                                                              defaults={'responsibility': 'Coordinator'})
        counts['pengampu']['baru' if created else 'sudah_ada'] += 1

    for code, nim in parsed['enrolment']:
        _, created = Enrollment.objects.get_or_create(class_ref=classes[code], student=student(nim),
                                                      defaults={'status': 'Enrolled'})
        counts['peserta']['baru' if created else 'sudah_ada'] += 1

    advice_errors = []
    for nim, advisor, start, end in parsed['advising']:
        st = student(nim)
        same = StudentAdvisor.objects.filter(student=st, starts_on=start).first()
        if same:
            if same.advisor_id != advisor.pk or same.ends_on != end:
                advice_errors.append(f'Perwalian {nim} mulai {start} sudah ada dengan wali atau tanggal selesai berbeda. Data lama tidak diubah.')
            else:
                counts['perwalian']['sudah_ada'] += 1
            continue
        overlap = StudentAdvisor.objects.filter(student=st).filter(
            Q(ends_on__isnull=True) | Q(ends_on__gte=start))
        if end:
            overlap = overlap.filter(starts_on__lte=end)
        if overlap.exists():
            advice_errors.append(f'Perwalian {nim} mulai {start} bertumpuk dengan perwalian yang masih berlaku.')
            continue
        _save(StudentAdvisor(student=st, advisor=advisor, starts_on=start, ends_on=end))
        counts['perwalian']['baru'] += 1
    if advice_errors:
        _reject(advice_errors)

    audit(actor, 'ImportDataDasarKelas', None,
          {'berkas': filename, 'sha256': hashlib.sha256(data).hexdigest(), 'jumlah': counts},
          curriculum=curriculum)
    if not terapkan:
        transaction.set_rollback(True)
    return {'counts': counts, 'applied': terapkan}
