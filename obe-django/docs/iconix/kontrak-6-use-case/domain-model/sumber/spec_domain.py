"""Domain model OBELIKS untuk kontrak 6 use case: kelas, atribut penting, relasi FK, multiplisitas. Tanpa operasi."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'uc1-mengelola-kurikulum' / 'sumber'))
from iconix_draw import class_diagram  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
OUT.mkdir(parents=True, exist_ok=True)

C = {i: x for i, x in enumerate([70, 350, 610, 870, 1130, 1480, 1740])}
R = {0: 110, 1: 290, 2: 460, 3: 660, 4: 840, 5: 1030, 6: 1270, 7: 1440}


def at(c, r, attrs):
    return {'x': C[c], 'y': R[r], 'attrs': attrs}


classes = {
    # Pengguna
    'Role': at(0, 0, ['code', 'name']),
    'UserRole': at(0, 1, []),
    'AppUser': at(0, 2, ['name', 'email', 'status']),
    # Kurikulum
    'Cohort': at(1, 0, ['entry_year', 'status']),
    'Program': at(2, 0, ['code', 'name']),
    'FormulaPolicy': at(4, 0, ['code', 'version', 'threshold', 'target_percent', 'missing_score_rule',
                               'draft_rule', 'effective_from']),
    'Curriculum': at(2, 1, ['code', 'version', 'total_points', 'status', 'approved_at', 'owner : AppUser']),
    'Cpl': at(3, 1, ['code', 'statement', 'version', 'status', 'owner : AppUser']),
    'OutcomeTarget': at(4, 1, ['threshold', 'target_percent', 'set_at', 'set_by : AppUser']),
    'Period': at(5, 1, ['code', 'starts_on', 'ends_on', 'closed_at']),
    'Course': at(1, 2, ['code', 'name', 'credits']),
    'CurriculumCourse': at(2, 2, ['semester']),
    'CourseCplMap': at(3, 2, ['contribution', 'version', 'status', 'rationale']),
    # Kelas dan RPS
    'StudentAdvisor': at(0, 3, ['starts_on', 'ends_on']),
    'TeachingAssignment': at(1, 3, ['responsibility']),
    'ClassSection': at(2, 3, ['code', 'delivery_type', 'status']),
    'CpmkCplMap': at(3, 3, ['contribution', 'rationale', 'status']),
    'Cpmk': at(4, 3, ['code', 'statement', 'bloom_domain', 'bloom_level', 'version', 'status']),
    'Student': at(0, 4, ['nim', 'status']),
    'RpsMeeting': at(1, 4, ['week', 'topic', 'method', 'minutes']),
    'Rps': at(2, 4, ['version', 'title', 'status', 'submitted_at', 'verified_at', 'author : AppUser',
                     'verified_by : AppUser [0..1]']),
    'RpsCpmk': at(3, 4, []),
    'Enrollment': at(1, 5, ['status']),
    'Assessment': at(2, 5, ['code', 'name', 'type', 'course_weight', 'max_score', 'status', 'due_at']),
    'AssessmentCpmkMap': at(3, 5, ['weight']),
    # Nilai dan capaian
    'Score': at(1, 6, ['attempt', 'raw_score', 'rubric_score_total', 'status', 'released_at', 'graded_by : AppUser']),
    'AchievementSource': at(2, 6, ['coefficient', 'standardized_score']),
    'CalculationRun': at(4, 6, ['started_at', 'completed_at', 'status', 'input_sha256']),
    'Achievement': at(3, 7, ['scope', 'value', 'target', 'unit', 'valid_count', 'attained_count', 'status']),
    # [I] data workbook historis
    'ImportedCourseCplMap': at(5, 3, ['raw_weight', 'source_sheet', 'class_ref : ClassSection', 'cpl : Cpl']),
    'ImportedDataset': at(6, 3, ['source_name', 'source_sha256', 'imported_at', 'status', 'threshold',
                                 'target_percent', 'curriculum : Curriculum', 'cohort : Cohort']),
    'ImportedCourseResult': at(5, 4, ['final_score', 'source_sheet', 'source_row', 'class_ref : ClassSection',
                                      'student : Student']),
    'ImportedCplMeasurement': at(6, 5, ['value', 'coverage_percent', 'threshold', 'status', 'period : Period',
                                        'student : Student', 'cpl : Cpl']),
}

W = 200


def A(child, parent, cm='*', pm='1', **kw):
    d = {'child': child, 'parent': parent, 'cm': cm, 'pm': pm}
    d.update(kw)
    return d


assocs = [
    # Pengguna
    A('UserRole', 'Role'),
    A('UserRole', 'AppUser'),
    A('UserRole', 'Program'),
    # Kurikulum
    A('Curriculum', 'Program'),
    A('Course', 'Program', cs=('top', 0.9), ps=('bottom', 0.05)),
    A('Cohort', 'Program'),
    A('Cohort', 'Curriculum'),
    A('FormulaPolicy', 'Program'),
    A('CurriculumCourse', 'Curriculum'),
    A('CurriculumCourse', 'Course'),
    A('Cpl', 'Curriculum'),
    A('CourseCplMap', 'CurriculumCourse'),
    A('CourseCplMap', 'Cpl'),
    A('OutcomeTarget', 'Cpl', pm='0..1'),
    A('OutcomeTarget', 'Period'),
    A('OutcomeTarget', 'FormulaPolicy'),
    A('OutcomeTarget', 'Cpmk', pm='0..1', cs=('bottom', 0.5), ps=('top', 0.5)),
    # Kelas dan RPS
    A('ClassSection', 'CurriculumCourse'),
    A('ClassSection', 'Cohort', cs=('left', 0.25), ps=('bottom', 0.35),
      via=[(C[2] - 30, R[3] + 19), (C[2] - 30, R[2] - 22), (C[1] + 70, R[2] - 22)]),
    A('ClassSection', 'Period', cs=('bottom', 0.8), ps=('bottom', 0.5),
      via=[(C[2] + 160, R[4] - 32), (C[4] + W + 105, R[4] - 32), (C[4] + W + 105, R[2] - 0), (C[5] + 100, R[2])]),
    A('TeachingAssignment', 'ClassSection'),
    A('TeachingAssignment', 'AppUser'),
    A('Student', 'Cohort', cs=('right', 0.3), ps=('left', 0.5),
      via=[(C[1] - 30, R[4] + 19), (C[1] - 30, R[0] + 31)]),
    A('Student', 'AppUser', cm='0..1', cs=('left', 0.5), ps=('left', 0.7),
      via=[(C[0] - 40, R[4] + 31), (C[0] - 40, R[2] + 54)]),
    A('StudentAdvisor', 'Student'),
    A('StudentAdvisor', 'AppUser'),
    A('Enrollment', 'ClassSection', cs=('top', 0.95), ps=('bottom', 0.05)),
    A('Enrollment', 'Student'),
    A('Rps', 'ClassSection'),
    A('RpsMeeting', 'Rps'),
    A('Cpmk', 'Course', cs=('top', 0.75), ps=('bottom', 0.5),
      via=[(C[4] + 150, R[3] - 52), (C[1] + 100, R[3] - 52)]),
    A('RpsCpmk', 'Rps'),
    A('RpsCpmk', 'Cpmk'),
    A('CpmkCplMap', 'RpsCpmk'),
    A('CpmkCplMap', 'CourseCplMap'),
    A('Assessment', 'Rps'),
    A('AssessmentCpmkMap', 'Assessment'),
    A('AssessmentCpmkMap', 'RpsCpmk'),
    # Nilai dan capaian
    A('Score', 'Enrollment'),
    A('Score', 'Assessment'),
    A('CalculationRun', 'ClassSection', cs=('top', 0.4), ps=('right', 0.8),
      via=[(C[4] + 80, R[5] - 22), (C[3] - 30, R[5] - 22), (C[3] - 30, R[3] + 62)]),
    A('CalculationRun', 'FormulaPolicy', cs=('right', 0.5), ps=('right', 0.5),
      via=[(C[4] + W + 55, R[6] + 46), (C[4] + W + 55, R[0] + 68)]),
    A('Achievement', 'CalculationRun'),
    A('Achievement', 'OutcomeTarget', cs=('right', 0.6),
      ps=('right', 0.92), via=[(C[4] + W + 80, R[7] + 82), (C[4] + W + 80, R[1] + 69)]),
    A('Achievement', 'Student', pm='0..1', cs=('left', 0.6), ps=('bottom', 0.5),
      via=[(C[0] + 100, R[7] + 82)]),
    A('AchievementSource', 'Achievement'),
    A('AchievementSource', 'Score'),
    A('AchievementSource', 'AssessmentCpmkMap'),
    A('AchievementSource', 'CpmkCplMap', pm='0..1', cs=('right', 0.5), ps=('right', 0.6),
      via=[(C[3] + W + 30, R[6] + 31), (C[3] + W + 30, R[3] + 46)]),
    # [I] data workbook historis
    A('ImportedCourseCplMap', 'ImportedDataset'),
    A('ImportedCourseResult', 'ImportedDataset'),
    A('ImportedCplMeasurement', 'ImportedDataset'),
]

PAD = 18


def frame(name, cols, rows, members, dash=None, extra_bottom=0):
    x0, x1 = C[cols[0]] - PAD, C[cols[1]] + W + PAD
    y0 = R[rows[0]] - PAD
    y1 = max(R[r] for r in range(rows[0], rows[1] + 1)) + 175 + extra_bottom
    return {'name': name, 'rect': (x0, y0, x1 - x0, y1 - y0), 'members': members, 'dash': dash}


packages = [
    {'name': 'Pengguna', 'rect': (C[0] - PAD, R[0] - PAD, W + 2 * PAD, R[2] + 77 + PAD - (R[0] - PAD)),
     'members': ['AppUser', 'Role', 'UserRole']},
    {'name': 'Kurikulum (UC1)', 'rect': (C[1] - PAD, R[0] - PAD, C[5] + W + PAD - (C[1] - PAD), R[2] + 92 + PAD - (R[0] - PAD)),
     'members': ['Program', 'Curriculum', 'Course', 'CurriculumCourse', 'Cpl', 'CourseCplMap', 'OutcomeTarget',
                 'Period', 'FormulaPolicy', 'Cohort']},
    {'name': 'Kelas dan RPS (UC2)', 'rect': (C[0] - PAD, R[3] - PAD, C[4] + W + PAD - (C[0] - PAD), R[5] + 137 + PAD - (R[3] - PAD)),
     'members': ['ClassSection', 'TeachingAssignment', 'Student', 'StudentAdvisor', 'Enrollment', 'Rps', 'RpsMeeting',
                 'Cpmk', 'RpsCpmk', 'CpmkCplMap', 'Assessment', 'AssessmentCpmkMap']},
    {'name': 'Nilai dan capaian (UC3, dibaca UC4–UC6)', 'rect': (C[1] - PAD, R[6] - PAD, C[4] + W + PAD - (C[1] - PAD), R[7] + 137 + PAD - (R[6] - PAD)),
     'members': ['Score', 'CalculationRun', 'Achievement', 'AchievementSource']},
    {'name': '[I] Data workbook historis (dibaca UC4/UC5)', 'rect': (C[5] - PAD, R[3] - PAD, C[6] + W + PAD - (C[5] - PAD), R[5] + 137 + PAD - (R[3] - PAD)),
     'members': ['ImportedDataset', 'ImportedCourseCplMap', 'ImportedCourseResult', 'ImportedCplMeasurement'], 'dash': '7 4'},
]

legend = [
    'Cara membaca:',
    '• Garis = relasi foreign key (FK) di obe/models.py. Ujung "1" ada di kelas yang dirujuk,',
    '  ujung "*" di kelas yang memegang FK. "0..1" = FK boleh kosong (null=True).',
    '• "nama : Kelas" di dalam kotak = FK yang ditulis sebagai atribut, bukan garis:',
    '  FK pelaku ke AppUser (owner, set_by, author, verified_by, graded_by) dan',
    '  FK paket [I] ke paket lain. Secara UML keduanya setara dengan asosiasi.',
    '• Nama FK yang berbeda dari nama kelas: class_ref → ClassSection, target_ref →',
    '  OutcomeTarget, advisor → AppUser, assessment_map → AssessmentCpmkMap.',
    '• Tanpa operasi: operasi baru muncul di class diagram (room 4).',
    '• Nama kelas dan atribut sama persis dengan kode (KV-2). Kolom id tidak ditulis.',
    '• Paket [I] (garis putus-putus) hanya berisi data workbook historis hasil impor;',
    '  tidak punya rantai asesmen → CPMK sehingga tidak bisa ditelusuri di UC6.',
]

spec = {
    'title': 'Domain model OBELIKS — entity yang dipakai kontrak 6 use case (UC1–UC6)',
    'subtitle': 'Sumber: obe/models.py (10 Des 2026). 33 kelas: 29 kelas inti + 4 kelas [I]. Hitam putih, tanpa operasi.',
    'w': 1990, 'h': 1660, 'classes': classes, 'assocs': assocs, 'packages': packages,
    'legend': legend, 'legend_xy': (C[5] - 10, R[6] - 10),
}

if __name__ == '__main__':
    class_diagram(spec, OUT / 'domain-model.png', OUT / 'domain-model.puml')
    print('ok')
