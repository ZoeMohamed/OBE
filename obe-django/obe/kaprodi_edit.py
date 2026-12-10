"""Browser editing reuses the Excel contract; approved versions stay immutable."""
from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max
from openpyxl import Workbook

from .dosen_import import _bytes
from .kaprodi_import import FRAME_SHEETS, _require_kaprodi, import_curriculum_workbook, latest_cpls
from .models import Cohort, Curriculum, CurriculumCourse, CourseCplMap, Student, ClassSection, ImportedDataset
from .services import audit


class CurriculumEditForm(forms.Form):
    total_points = forms.DecimalField(label='Anggaran poin', min_value=0.00000001,
                                     max_digits=20, decimal_places=8)


class CourseRow(forms.Form):
    kode = forms.CharField(label='Kode MK')
    nama = forms.CharField(label='Nama mata kuliah')
    sks = forms.IntegerField(label='SKS', min_value=1)
    semester = forms.IntegerField(label='Semester', min_value=1, max_value=8)


class CplRow(forms.Form):
    kode = forms.CharField(label='Kode CPL')
    pernyataan = forms.CharField(label='Pernyataan', widget=forms.Textarea(attrs={'rows': 2}))


class WeightRow(forms.Form):
    kode_mk = forms.CharField(label='Kode MK')
    kode_cpl = forms.CharField(label='Kode CPL')
    bobot = forms.DecimalField(label='Bobot', min_value=0.00000001, max_value=1, max_digits=20, decimal_places=8)
    alasan = forms.CharField(label='Alasan')


class CohortLinkForm(forms.Form):
    entry_year = forms.IntegerField(label='Tahun masuk angkatan', min_value=1900, max_value=9999,
                                   widget=forms.NumberInput(attrs={'placeholder': 'Contoh: 2027'}))


def edit_formsets(cur, data=None):
    courses = list(CurriculumCourse.objects.filter(curriculum=cur).select_related('course').order_by('semester', 'course__code'))
    cpls = latest_cpls(cur)
    weights = {}
    for m in CourseCplMap.objects.filter(curriculum_course__curriculum=cur, cpl__in=cpls, status='Approved').select_related('curriculum_course__course', 'cpl').order_by('version'):
        weights[(m.curriculum_course_id, m.cpl_id)] = m
    specs = [
        ('MataKuliah', 'Mata kuliah dan semester', CourseRow, [dict(kode=c.course.code, nama=c.course.name, sks=c.course.credits, semester=c.semester) for c in courses]),
        ('CPL', 'Capaian pembelajaran lulusan', CplRow, [dict(kode=c.code, pernyataan=c.statement) for c in cpls]),
        ('Bobot', 'Bobot mata kuliah terhadap CPL', WeightRow, [dict(kode_mk=m.curriculum_course.course.code, kode_cpl=m.cpl.code, bobot=m.contribution, alasan=m.rationale) for m in weights.values()]),
    ]
    return [{'sheet': sheet, 'title': title, 'forms': forms.formset_factory(row, extra=1, can_delete=True)(data, initial=initial, prefix=sheet)}
            for sheet, title, row, initial in specs]


@transaction.atomic
def save_curriculum_revision(user, pk, total_points, tables):
    cur = Curriculum.objects.select_for_update().get(pk=pk)
    actor = _require_kaprodi(user, cur.program_id)
    version = (Curriculum.objects.filter(program=cur.program, code=cur.code).aggregate(n=Max('version'))['n'] or 0) + 1
    wb = Workbook()
    wb.remove(wb.active)
    for sheet, columns in FRAME_SHEETS.items():
        ws = wb.create_sheet(sheet)
        ws.append(columns)
        if sheet == 'Kurikulum':
            rows = [dict(kode=cur.code, versi=version, anggaran_poin=total_points)]
        elif sheet == 'Pemetaan_CPL':
            # Formulir web memakai nama lama "bobot"; sheet impor memakai kolom kontribusi.
            rows = [dict(row, kontribusi=row['bobot']) for row in tables['Bobot']]
        else:
            rows = tables[sheet]
        for row in rows:
            ws.append([row[column] for column in columns])
    result = import_curriculum_workbook(user, cur.program_id, _bytes(wb), 'editor-kurikulum.xlsx', terapkan=True)
    audit(actor, 'ReviseCurriculum', {'curriculum': cur.pk, 'version': cur.version},
          {'curriculum': result['curriculum'].pk, 'version': version}, curriculum=result['curriculum'])
    return result


@transaction.atomic
def link_cohort(user, pk, entry_year):
    cur = Curriculum.objects.select_for_update().get(pk=pk)
    actor = _require_kaprodi(user, cur.program_id)
    if cur.status not in ('Approved', 'Active'):
        raise ValidationError('Angkatan hanya dapat ditautkan ke kurikulum yang sudah sah.')
    if not 1900 <= entry_year <= 9999:
        raise ValidationError('Tahun masuk harus antara 1900 dan 9999.')
    cohort = Cohort.objects.select_for_update().filter(program=cur.program, entry_year=entry_year).first()
    before = {'curriculum': cohort.curriculum_id if cohort else None}
    if cohort and cohort.curriculum_id == cur.pk:
        return cohort, False
    if cohort and (Student.objects.filter(cohort=cohort).exists() or ClassSection.objects.filter(cohort=cohort).exists() or ImportedDataset.objects.filter(cohort=cohort).exists()):
        raise ValidationError('Angkatan ini sudah memiliki mahasiswa, kelas, atau data impor. Kurikulumnya tidak dapat dipindahkan melalui halaman ini karena akan mengubah konteks riwayat akademik.')
    if cohort is None:
        cohort = Cohort(program=cur.program, entry_year=entry_year, status='Active')
    cohort.curriculum = cur
    cohort.full_clean()
    cohort.save()
    audit(actor, 'LinkCohortCurriculum', before,
          {'cohort': cohort.pk, 'entry_year': entry_year, 'curriculum': cur.pk}, curriculum=cur)
    return cohort, True


@transaction.atomic
def update_targets(user, pk, changes, reason):
    """Ubah ambang dan target CPL kurikulum ini. Nilai lama tercatat di audit; snapshot lama tidak berubah."""
    from decimal import Decimal, InvalidOperation
    from django.utils import timezone
    from .models import OutcomeTarget
    cur = Curriculum.objects.select_for_update().get(pk=pk)
    actor = _require_kaprodi(user, cur.program_id)
    reason = (reason or '').strip()
    if not reason:
        raise ValidationError('Alasan perubahan wajib diisi.')
    targets = {t.pk: t for t in OutcomeTarget.objects.select_for_update().filter(cpl__curriculum=cur).select_related('cpl', 'period')}
    errors, updates = [], []
    for target_id, (threshold, percent) in changes.items():
        t = targets.get(target_id)
        if t is None:
            errors.append('Target tidak ditemukan pada kurikulum ini.'); continue
        try:
            new = (Decimal(str(threshold).replace(',', '.')), Decimal(str(percent).replace(',', '.')))
        except (InvalidOperation, ValueError):
            errors.append(f'{t.cpl.code} {t.period.code}: ambang dan target harus angka.'); continue
        if not all(v.is_finite() and 0 <= v <= 100 for v in new):
            errors.append(f'{t.cpl.code} {t.period.code}: ambang dan target harus 0–100.'); continue
        if new != (t.threshold, t.target_percent):
            updates.append((t, new))
    if errors:
        raise ValidationError(errors)
    if not updates:
        raise ValidationError('Tidak ada nilai yang berubah.')
    now = timezone.now()
    before, after = [], []
    for t, (threshold, percent) in updates:
        before.append({'cpl': t.cpl.code, 'periode': t.period.code, 'ambang': t.threshold, 'target': t.target_percent,
                       'ditetapkan_oleh': t.set_by_id})
        t.threshold, t.target_percent, t.set_by, t.set_at = threshold, percent, actor, now
        t.full_clean(); t.save()
        after.append({'cpl': t.cpl.code, 'periode': t.period.code, 'ambang': threshold, 'target': percent})
    audit(actor, 'EditTargetCPL', {'target': before}, {'target': after, 'alasan': reason}, curriculum=cur)
    return len(updates)
