"""Reproduce profile loss after a CPMK revision, using ONLY an in-memory DB.

Run from obe-django with .venv/bin/python docs/audit/2026-12-10/probe_rps_profile.py.
No reference DB, credentials, or real student rows are read or changed.
"""
import io
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.conf import settings

settings.DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
import django

django.setup()
from django.core.management import call_command
from django.db import connection
from openpyxl import load_workbook
from obe.models import AppUser, Achievement, ClassSection, Student
from obe.dosen_import import (
    build_rps_template, build_score_template, import_rps_workbook, import_score_workbook,
)
from obe.services import (
    submit_rps, verify_rps, release_class_scores, calculate_class, build_student_cpl_profile,
)

assert connection.settings_dict['NAME'] == ':memory:'
call_command('migrate', verbosity=0, stdout=io.StringIO())
call_command('seed_demo', stdout=io.StringIO())


def actor(pk):
    return SimpleNamespace(is_superuser=False, loginprofile=SimpleNamespace(domain_user=AppUser.objects.get(pk=pk)))


def packed(wb):
    stream = io.BytesIO()
    wb.save(stream)
    return stream.getvalue()


teacher, reviewer = actor('U02'), actor('U03')
cl = ClassSection.objects.get(pk='K66')
student = Student.objects.get(nim='2026IF001')  # Synthetic seed fixture.
results = []
for revise in (False, True):
    wb = load_workbook(io.BytesIO(build_rps_template(cl)))
    if revise:
        for row in wb['CPMK'].iter_rows(min_row=2):
            row[1].value = str(row[1].value) + ' (revisi simulasi audit)'
    rps, _ = import_rps_workbook(teacher, cl.pk, packed(wb), 'dummy-rps.xlsx')
    submit_rps(teacher, rps.pk)
    verify_rps(reviewer, rps.pk)
    wb = load_workbook(io.BytesIO(build_score_template(cl)))
    for row in wb['Nilai'].iter_rows(min_row=2):
        values = (94, 92, 90) if row[0].value == student.nim else (80, 80, 80)
        for cell, value in zip(row[2:], values):
            cell.value = value
    import_score_workbook(teacher, cl.pk, packed(wb), 'dummy-scores.xlsx')
    release_class_scores(teacher, cl.pk)
    run = calculate_class(teacher, cl.pk)
    achievements = Achievement.objects.filter(run=run, student=student, scope='Student')
    profile = build_student_cpl_profile(student)
    results.append({
        'scenario': 'revised_cpmk_statements' if revise else 'unchanged_seed_cpmks',
        'rps_version': rps.version,
        'run_status': run.status,
        'student_cpl_achievements': achievements.filter(target_ref__cpl__isnull=False).count(),
        'student_cpmk_achievements': achievements.filter(target_ref__cpmk__isnull=False).count(),
        'student_profile_groups': len(profile['groups']),
        'class_cpl_values': {a.target_ref.cpl.code: str(a.value) for a in achievements.filter(target_ref__cpl__isnull=False)},
        'profile_cpl_values': {g['code']: str(g['value']) for g in profile['groups']},
    })
print(json.dumps({'database': ':memory:', 'results': results}, indent=2))
assert results[0]['student_profile_groups'] > 0
assert results[1]['student_cpl_achievements'] > 0
assert results[1]['student_profile_groups'] == 0
connection.close()
