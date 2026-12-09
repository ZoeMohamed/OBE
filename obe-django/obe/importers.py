"""Validated parser and importer for the historical CPL assessment workbook."""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from .models import (
    AppUser, ClassSection, Cohort, Cpl, Course, Curriculum, CurriculumCourse,
    Enrollment, ImportedCourseCplMap, ImportedCourseResult,
    ImportedCplMeasurement, ImportedCplSource, ImportedDataset, Period,
    Program, Student,
)


D = Decimal
Q8 = D('.00000001')
SUMMARY_SHEETS = {1: 'Mhs-Smt1', 2: 'Mhs-Smt2', 3: 'Mhs-Smt3', 4: 'Mhs-Smt4'}


@dataclass(frozen=True)
class StudentRow:
    nim: str
    name: str


@dataclass(frozen=True)
class ResultRow:
    nim: str
    name: str
    class_code: str
    score: Decimal
    source_row: int


@dataclass(frozen=True)
class CourseSheet:
    sheet: str
    code: str
    name: str
    semester: int
    mappings: tuple[tuple[str, Decimal], ...]
    results: tuple[ResultRow, ...]


@dataclass(frozen=True)
class ParsedWorkbook:
    path: Path
    sha256: str
    cohort_year: int
    students: tuple[StudentRow, ...]
    courses: tuple[CourseSheet, ...]
    expected_weights: dict[tuple[int, str], Decimal]
    warnings: tuple[str, ...]


def _decimal(value) -> Decimal:
    return D(str(value)).quantize(Q8)


def _cpl_code(value) -> str:
    match = re.search(r'CPL\s*[- ]?\s*(\d+)', str(value).upper())
    if not match:
        raise ValueError(f'Label CPL tidak dikenali: {value!r}')
    return f'CPL-{int(match.group(1)):02d}'


def _sheet_rows(workbook, name):
    return list(workbook[name].iter_rows(values_only=True))


def parse_cpl_workbook(path: str | Path) -> ParsedWorkbook:
    """Read and validate a workbook without mutating it or the database."""
    try:
        from openpyxl import load_workbook
    except ImportError as exc:  # pragma: no cover - deployment guard
        raise RuntimeError('openpyxl belum terpasang; jalankan pip install -r requirements.txt') from exc

    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f'File tidak ditemukan: {path}')
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    wb = load_workbook(path, data_only=True, read_only=True)
    missing = set(SUMMARY_SHEETS.values()) - set(wb.sheetnames)
    if missing:
        raise ValueError(f'Sheet ringkasan tidak lengkap: {sorted(missing)}')

    roster_rows = _sheet_rows(wb, 'Mhs-Smt1')
    students = []
    seen_nims = set()
    for row_no, row in enumerate(roster_rows[5:], start=6):
        nim = str(row[1]).strip() if len(row) > 1 and row[1] is not None else ''
        name = str(row[2]).strip() if len(row) > 2 and row[2] is not None else ''
        if not nim:
            continue
        if nim in seen_nims:
            raise ValueError(f'NIM duplikat pada roster, baris {row_no}: {nim}')
        if not name:
            raise ValueError(f'Nama kosong pada roster, baris {row_no}: {nim}')
        seen_nims.add(nim)
        students.append(StudentRow(nim, name))
    if not students:
        raise ValueError('Roster mahasiswa kosong.')
    cohort_tokens = {s.nim[6:8] for s in students if len(s.nim) >= 8 and s.nim[6:8].isdigit()}
    if len(cohort_tokens) != 1:
        raise ValueError(f'Angkatan tidak dapat diinferensikan secara tunggal dari NIM: {sorted(cohort_tokens)}')
    cohort_year = 2000 + int(next(iter(cohort_tokens)))

    summary_maps = defaultdict(dict)
    for semester, sheet_name in SUMMARY_SHEETS.items():
        rows = _sheet_rows(wb, sheet_name)
        current_cpl = None
        width = max(len(row) for row in rows[:4])
        for col in range(5, width):
            label = rows[0][col] if col < len(rows[0]) else None
            if label:
                current_cpl = _cpl_code(label)
            course_code = rows[1][col] if col < len(rows[1]) else None
            weight = rows[2][col] if col < len(rows[2]) else None
            if course_code is None:
                continue
            if current_cpl is None or not isinstance(weight, (int, float, Decimal)) or weight <= 0:
                raise ValueError(f'Mapping tidak valid di {sheet_name} kolom {col + 1}.')
            key = (str(course_code).strip().upper(), current_cpl)
            parsed_weight = _decimal(weight)
            if key in summary_maps[semester] and summary_maps[semester][key] != parsed_weight:
                raise ValueError(f'Mapping ganda tidak konsisten di {sheet_name}: {key}')
            summary_maps[semester][key] = parsed_weight

    courses = []
    warnings = []
    course_sheet_names = [
        name for name in wb.sheetnames
        if name not in set(SUMMARY_SHEETS.values()) and not name.startswith('Akm-')
    ]
    for sheet_name in course_sheet_names:
        rows = _sheet_rows(wb, sheet_name)
        if len(rows) < 4:
            raise ValueError(f'Sheet {sheet_name} terlalu pendek.')
        code = str(rows[0][2]).strip().upper()
        name = str(rows[0][3]).strip()
        mappings = []
        for col, label in enumerate(rows[0]):
            if isinstance(label, str) and 'BOBOT CPL' in label.upper():
                weight = rows[1][col] if col < len(rows[1]) else None
                if not isinstance(weight, (int, float, Decimal)) or weight <= 0:
                    raise ValueError(f'Bobot CPL tidak valid di {sheet_name} kolom {col + 1}.')
                mappings.append((_cpl_code(label), _decimal(weight)))
        if not mappings:
            raise ValueError(f'{sheet_name} tidak memiliki Bobot CPL.')

        results = []
        semesters = set()
        sheet_nims = set()
        for row_no, row in enumerate(rows[3:], start=4):
            nim = str(row[2]).strip() if len(row) > 2 and row[2] is not None else ''
            if not nim:
                continue
            if nim not in seen_nims:
                raise ValueError(f'{sheet_name}!C{row_no}: NIM {nim} tidak ada di roster.')
            if nim in sheet_nims:
                raise ValueError(f'{sheet_name}!C{row_no}: NIM {nim} duplikat dalam satu MK.')
            semester = int(row[4])
            semesters.add(semester)
            score = row[6]
            if not isinstance(score, (int, float, Decimal)) or not 0 <= score <= 100:
                raise ValueError(f'{sheet_name}!G{row_no}: nilai akhir harus 0..100, ditemukan {score!r}.')
            class_code = str(row[1]).strip().upper() if row[1] is not None else 'TANPA-KELAS'
            student_name = str(row[3]).strip() if row[3] is not None else ''
            results.append(ResultRow(nim, student_name, class_code, _decimal(score), row_no))
            sheet_nims.add(nim)
        if len(semesters) != 1:
            raise ValueError(f'{sheet_name}: semester harus tunggal, ditemukan {sorted(semesters)}.')
        semester = next(iter(semesters))
        actual = {(code, cpl): weight for cpl, weight in mappings}
        expected = {key: value for key, value in summary_maps[semester].items() if key[0] == code}
        if set(actual) != set(expected):
            raise ValueError(f'CPL yang dipetakan pada {sheet_name} berbeda dari Mhs-Smt{semester}: sheet={actual}, summary={expected}')
        for key, summary_weight in expected.items():
            if actual[key] != summary_weight:
                warnings.append(
                    f'{sheet_name} {key[0]}→{key[1]}: bobot sheet detail {actual[key]} '
                    f'berbeda dari tabel mapping Mhs-Smt{semester} {summary_weight}; '
                    'impor memakai tabel mapping.'
                )
        # Tabel mapping semester adalah master relasi MK→CPL. Kolom berbobot
        # pada sheet MK merupakan formula turunan dan dapat mengandung typo
        # (contoh JK22: 2 di detail, 3 di Mhs-Smt2).
        authoritative_mappings = tuple((cpl, weight) for (_, cpl), weight in expected.items())
        courses.append(CourseSheet(sheet_name, code, name, semester, authoritative_mappings, tuple(results)))

    # Every summary course must have exactly one source sheet in that semester.
    actual_keys = {(course.semester, course.code, cpl) for course in courses for cpl, _ in course.mappings}
    summary_keys = {(semester, code, cpl) for semester, items in summary_maps.items() for code, cpl in items}
    if actual_keys != summary_keys:
        raise ValueError(f'Mapping summary dan sheet MK tidak lengkap; hanya summary={sorted(summary_keys - actual_keys)}, hanya sheet={sorted(actual_keys - summary_keys)}')

    expected_weights = defaultdict(Decimal)
    for course in courses:
        for cpl, weight in course.mappings:
            expected_weights[(course.semester, cpl)] += weight
    return ParsedWorkbook(
        path=path, sha256=digest, cohort_year=cohort_year,
        students=tuple(students), courses=tuple(courses),
        expected_weights=dict(expected_weights),
        warnings=tuple(warnings),
    )


def workbook_report(parsed: ParsedWorkbook) -> dict:
    return {
        'sha256': parsed.sha256,
        'cohort_year': parsed.cohort_year,
        'students': len(parsed.students),
        'course_sheets': len(parsed.courses),
        'course_results': sum(len(course.results) for course in parsed.courses),
        'cpl_codes': sorted({cpl for course in parsed.courses for cpl, _ in course.mappings}),
        'semesters': sorted({course.semester for course in parsed.courses}),
        'warnings': list(parsed.warnings),
    }


def _period_code(year, semester):
    academic_start = year + (semester - 1) // 2
    term = 'GANJIL' if semester % 2 else 'GENAP'
    return f'{academic_start}/{academic_start + 1} {term}'


def _stable_id(prefix, *parts):
    body = '|'.join(str(part) for part in parts)
    return f'{prefix}-{hashlib.sha256(body.encode()).hexdigest()[:24]}'


@transaction.atomic
def import_cpl_workbook(parsed: ParsedWorkbook, *, program: Program, curriculum: Curriculum,
                        cohort: Cohort, threshold=D('60'), target_percent=None):
    """Persist a parsed workbook and materialize student×period×CPL facts."""
    existing = ImportedDataset.objects.filter(source_sha256=parsed.sha256).first()
    if existing:
        return existing, False
    if cohort.entry_year != parsed.cohort_year:
        raise ValueError(f'Workbook angkatan {parsed.cohort_year}, tetapi cohort DB {cohort.entry_year}.')
    if curriculum.program_id != program.id or cohort.program_id != program.id:
        raise ValueError('Program, kurikulum, dan angkatan tidak konsisten.')

    dataset_id = f'XLSX-{parsed.sha256[:12]}'
    ImportedDataset.objects.filter(curriculum=curriculum, cohort=cohort, status='Active').update(status='Archived')
    dataset = ImportedDataset.objects.create(
        id=dataset_id, curriculum=curriculum, cohort=cohort,
        source_name=parsed.path.name, source_sha256=parsed.sha256,
        imported_at=timezone.now(), status='Active', threshold=threshold,
        target_percent=target_percent,
        notes=(
            'Nilai akhir MK dan bobot MK→CPL dari workbook; tidak mengandung CPMK, assessment, atau rubrik.'
            + (f' Peringatan: {" | ".join(parsed.warnings)}' if parsed.warnings else '')
        ),
    )

    # Roster is shared with the normal student directory, while imported facts
    # remain source-isolated by dataset.
    student_by_nim = {}
    for row in parsed.students:
        student = Student.objects.filter(nim=row.nim).first()
        if student is None:
            user = AppUser.objects.create(
                id=_stable_id('XLSX-U', row.nim), name=row.name,
                email=f'{row.nim}@anonim.invalid', status='Active',
            )
            student = Student.objects.create(
                id=_stable_id('XLSX-S', row.nim), user=user, cohort=cohort,
                nim=row.nim, status='Active',
            )
        elif student.cohort_id != cohort.id:
            raise ValueError(f'NIM {row.nim} sudah terhubung ke angkatan lain.')
        student_by_nim[row.nim] = student

    for _, cpl_code in parsed.expected_weights:
        Cpl.objects.get_or_create(
            curriculum=curriculum, code=cpl_code, version=1,
            defaults={
                'id': _stable_id('XLSX-CPL', curriculum.id, cpl_code),
                'statement': f'{cpl_code} — pernyataan tidak tersedia pada workbook sumber',
                'status': 'Active', 'owner': curriculum.owner,
            },
        )
    cpl_by_code = {
        item.code: item for item in Cpl.objects.filter(
            curriculum=curriculum,
            code__in={code for _, code in parsed.expected_weights},
            version=1,
        )
    }

    periods = {}
    for semester in {course.semester for course in parsed.courses}:
        code = _period_code(parsed.cohort_year, semester)
        period = Period.objects.filter(code=code).first()
        if period is None:
            raise ValueError(f'Periode {code} belum tersedia di database.')
        periods[semester] = period

    course_by_code = {}
    cc_by_code = {}
    for course_data in parsed.courses:
        if course_data.code not in course_by_code:
            inferred_credits = max(1, int(max(weight for _, weight in course_data.mappings)))
            course, _ = Course.objects.get_or_create(
                program=program, code=course_data.code,
                defaults={
                    'id': _stable_id('XLSX-MK', program.id, course_data.code),
                    'name': course_data.name, 'credits': inferred_credits,
                },
            )
            if course.name.strip().upper() != course_data.name.strip().upper():
                raise ValueError(f'Kode MK {course.code} sudah ada dengan nama berbeda: {course.name!r}.')
            course_by_code[course_data.code] = course
            cc, _ = CurriculumCourse.objects.get_or_create(
                curriculum=curriculum, course=course,
                defaults={
                    'id': _stable_id('XLSX-CC', curriculum.id, course.id),
                    'semester': course_data.semester,
                },
            )
            cc_by_code[course_data.code] = cc

    class_by_key = {}
    result_objects = []
    map_objects = []
    enrollment_objects = []
    for course_data in parsed.courses:
        period = periods[course_data.semester]
        for class_code in sorted({row.class_code for row in course_data.results}):
            class_key = (course_data.sheet, class_code)
            class_ref, _ = ClassSection.objects.get_or_create(
                curriculum_course=cc_by_code[course_data.code], period=period,
                code=f'XLSX-{course_data.sheet}-{class_code}',
                defaults={
                    'id': _stable_id('XLSX-KLS', curriculum.id, course_data.sheet, class_code),
                    'cohort': cohort, 'delivery_type': 'Historical import', 'status': 'Completed',
                },
            )
            if class_ref.cohort_id != cohort.id:
                raise ValueError(f'Kelas {class_ref.code} sudah terhubung ke angkatan lain.')
            class_by_key[class_key] = class_ref
            for cpl_code, raw_weight in course_data.mappings:
                map_objects.append(ImportedCourseCplMap(
                    id=_stable_id('XLSX-MAP', dataset.id, class_ref.id, cpl_code),
                    dataset=dataset, class_ref=class_ref, cpl=cpl_by_code[cpl_code],
                    raw_weight=raw_weight, source_sheet=course_data.sheet,
                ))
        for row in course_data.results:
            class_ref = class_by_key[(course_data.sheet, row.class_code)]
            student = student_by_nim[row.nim]
            enrollment_objects.append(Enrollment(
                id=_stable_id('XLSX-ENR', class_ref.id, student.id),
                class_ref=class_ref, student=student, status='Completed',
            ))
            result_objects.append(ImportedCourseResult(
                id=_stable_id('XLSX-RES', dataset.id, class_ref.id, student.id),
                dataset=dataset, class_ref=class_ref, student=student,
                final_score=row.score, source_sheet=course_data.sheet,
                source_row=row.source_row,
            ))
    Enrollment.objects.bulk_create(enrollment_objects, ignore_conflicts=True, batch_size=1000)
    ImportedCourseCplMap.objects.bulk_create(map_objects, batch_size=1000)
    ImportedCourseResult.objects.bulk_create(result_objects, batch_size=1000)

    maps_by_class = defaultdict(list)
    for item in ImportedCourseCplMap.objects.filter(dataset=dataset).select_related('cpl'):
        maps_by_class[item.class_ref_id].append(item)
    grouped = defaultdict(list)
    results = list(ImportedCourseResult.objects.filter(dataset=dataset).select_related('class_ref__period'))
    for result in results:
        for course_map in maps_by_class[result.class_ref_id]:
            grouped[(result.class_ref.period_id, result.student_id, course_map.cpl_id)].append((result, course_map))

    measurement_objects = []
    source_specs = []
    for (period_id, student_id, cpl_id), items in grouped.items():
        semester = next(
            course.semester for course in parsed.courses
            if course.sheet == items[0][0].source_sheet
        )
        expected = parsed.expected_weights[(semester, items[0][1].cpl.code)]
        measured = sum((course_map.raw_weight for _, course_map in items), D('0'))
        weighted_points = sum((result.final_score * course_map.raw_weight / D('100') for result, course_map in items), D('0'))
        # PAKET mahasiswa hanya berisi MK yang memang muncul pada transkrip
        # sumber. MK yang tidak diambil bukan nilai nol. `expected` tetap
        # disimpan sebagai konteks seluruh MK terpetakan pada periode.
        value = (weighted_points / measured * D('100')).quantize(Q8, rounding=ROUND_HALF_UP)
        coverage = (measured / expected * D('100')).quantize(Q8, rounding=ROUND_HALF_UP)
        measurement = ImportedCplMeasurement(
            id=_stable_id('XLSX-CPLM', dataset.id, period_id, student_id, cpl_id),
            dataset=dataset, period_id=period_id, student_id=student_id, cpl_id=cpl_id,
            value=value, weighted_points=weighted_points.quantize(Q8),
            measured_weight=measured, expected_weight=expected,
            coverage_percent=coverage, threshold=threshold,
            status='Achieved' if value >= threshold else 'Not Achieved',
        )
        measurement_objects.append(measurement)
        for result, course_map in items:
            coefficient = (course_map.raw_weight / measured).quantize(Q8)
            source_specs.append((measurement, result, course_map, coefficient,
                                 (result.final_score * coefficient).quantize(Q8)))
    ImportedCplMeasurement.objects.bulk_create(measurement_objects, batch_size=1000)
    ImportedCplSource.objects.bulk_create([
        ImportedCplSource(
            id=_stable_id('XLSX-SRC', measurement.id, result.id, course_map.id),
            measurement=measurement, course_result=result, course_map=course_map,
            coefficient=coefficient, contribution=contribution,
        )
        for measurement, result, course_map, coefficient, contribution in source_specs
    ], batch_size=1000)
    return dataset, True
