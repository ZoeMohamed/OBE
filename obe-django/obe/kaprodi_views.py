"""Halaman menu Kurikulum untuk Kaprodi (baca + impor) dan GPM (baca). K-01..K-06."""
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpResponse
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .akademik_import import build_basic_template, import_basic_workbook
from .workbook_convert import build_conversion, parse_upload
from .kaprodi_import import (
    build_curriculum_template, build_target_template, import_curriculum_workbook,
    import_target_workbook, latest_cpls,
)
from .models import *
from .permissions import role_programs
from .kaprodi_edit import CurriculumEditForm, CohortLinkForm, edit_formsets, save_curriculum_revision, link_cohort

XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


def _angka(value):
    """Decimal untuk layar tanpa nol di belakang koma: 0.10000000 -> 0,1."""
    text = format(Decimal(value).normalize(), 'f')
    return text.replace('.', ',')


def _readable_programs(user):
    programs = set(role_programs(user, ['KAPRODI', 'GPM']))
    if not programs and not user.is_superuser:
        raise PermissionDenied
    return programs


def _kaprodi_programs(user):
    return set(role_programs(user, ['KAPRODI']))


def _curriculum_or_404(user, pk):
    return get_object_or_404(Curriculum.objects.select_related('program', 'owner'),
                             pk=pk, program_id__in=_readable_programs(user))


def _download(data, name):
    response = HttpResponse(data, content_type=XLSX)
    response['Content-Disposition'] = f'attachment; filename="{name}"'
    return response


def _upload(request):
    f = request.FILES.get('berkas')
    if not f:
        raise ValidationError('Pilih berkas Excel lebih dulu.')
    if not f.name.lower().endswith('.xlsx'):
        raise ValidationError('Berkas harus berformat .xlsx.')
    return f


def _action(request):
    aksi = request.POST.get('aksi', '')
    if aksi not in ('periksa', 'impor'):
        raise ValidationError('Aksi tidak dikenal.')
    return aksi == 'impor'


def _rejected(request, exc):
    messages.error(request, 'Impor ditolak. Tidak ada data yang disimpan. Perbaiki hal berikut:')
    for text in exc.messages:
        messages.error(request, text)


@login_required
def curriculum_list(request):
    programs = _readable_programs(request.user)
    rows = (Curriculum.objects.filter(program_id__in=programs).select_related('program')
            .order_by('program__code', 'code', 'version'))
    for cur in rows:
        cur.course_count = CurriculumCourse.objects.filter(curriculum=cur).count()
        cur.cpl_count = Cpl.objects.filter(curriculum=cur).values('code').distinct().count()
        cur.weight_count = CourseCplMap.objects.filter(curriculum_course__curriculum=cur, status='Approved').count()
    import_programs = Program.objects.filter(pk__in=_kaprodi_programs(request.user)).order_by('code')
    return render(request, 'obe/curriculum_list.html', {
        'rows': rows, 'import_programs': import_programs, 'can_import': import_programs.exists(),
    })


def _class_rows(cur):
    """T06: kelas kurikulum ini beserta jumlah pengampu dan peserta."""
    from collections import Counter
    classes = list(ClassSection.objects.filter(curriculum_course__curriculum=cur)
                   .select_related('curriculum_course__course', 'period', 'cohort')
                   .order_by('-period__starts_on', 'code'))
    ids = [c.pk for c in classes]
    teachers = Counter(TeachingAssignment.objects.filter(class_ref_id__in=ids).values_list('class_ref_id', flat=True))
    members = Counter(Enrollment.objects.filter(class_ref_id__in=ids).values_list('class_ref_id', flat=True))
    for c in classes:
        c.n_pengampu, c.n_peserta = teachers[c.pk], members[c.pk]
    return classes


@login_required
def curriculum_detail(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    placed = list(CurriculumCourse.objects.filter(curriculum=cur).select_related('course')
                  .order_by('semester', 'course__code'))
    cpls = latest_cpls(cur)
    # K-05: versi Approved terbaru per pasangan MK–CPL.
    weights = {}
    for m in (CourseCplMap.objects.filter(curriculum_course__curriculum=cur, status='Approved', cpl__in=cpls)
              .select_related('cpl', 'curriculum_course__course').order_by('version')):
        m.tampil = _angka(m.contribution)
        weights[(m.curriculum_course_id, m.cpl_id)] = m
    matrix = [{'cc': cc, 'cells': [weights.get((cc.id, cpl.id)) for cpl in cpls]} for cc in placed]
    totals = [_angka(sum((m.contribution for (_, cpl_id), m in weights.items() if cpl_id == cpl.id), Decimal(0)))
              for cpl in cpls]
    unmeasured = [cpl.code for cpl in cpls if not any(cpl_id == cpl.id for (_, cpl_id) in weights)]
    rationales = sorted(weights.values(), key=lambda m: (m.curriculum_course.course.code, m.cpl.code))
    targets = (OutcomeTarget.objects.filter(cpl__in=cpls).select_related('cpl', 'period', 'formula', 'set_by')
               .order_by('period__starts_on', 'cpl__code'))
    return render(request, 'obe/curriculum_detail.html', {
        'cur': cur, 'placed': placed, 'total_credits': sum(cc.course.credits for cc in placed),
        'cpls': cpls, 'matrix': matrix, 'totals': totals, 'unmeasured': unmeasured,
        'rationales': rationales, 'targets': targets,
        'cohorts': Cohort.objects.filter(curriculum=cur).order_by('entry_year'),
        'cohort_form': CohortLinkForm(),
        'classes': _class_rows(cur),
        'can_import': request.user.is_superuser or cur.program_id in _kaprodi_programs(request.user),
    })


@login_required
def curriculum_template(request):
    if not request.user.is_superuser and not _kaprodi_programs(request.user):
        raise PermissionDenied
    return _download(build_curriculum_template(), 'template-kerangka-kurikulum.xlsx')


@login_required
def target_template(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    if not request.user.is_superuser and cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    safe = ''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in f'{cur.code}-v{cur.version}')
    return _download(build_target_template(cur), f'template-target-cpl-{safe}.xlsx')


@login_required
@require_POST
def curriculum_import(request):
    if not request.user.is_superuser and not _kaprodi_programs(request.user):
        raise PermissionDenied
    try:
        terapkan = _action(request)
        f = _upload(request)
        result = import_curriculum_workbook(request.user, request.POST.get('program', ''), f.read(), f.name,
                                            terapkan=terapkan)
    except ValidationError as exc:
        _rejected(request, exc)
        return redirect('curriculum_list')
    n = result['counts']
    body = (f'kurikulum {result["code"]} versi {result["version"]}: {n["mata_kuliah"]} mata kuliah '
            f'({n["mata_kuliah_baru"]} baru, {n["mata_kuliah_dipakai_ulang"]} dipakai ulang), '
            f'{n["cpl"]} CPL, {n["bobot"]} bobot pemetaan CPL, {n.get("target", 0)} target CPL'
            + (f', angkatan {", ".join(str(y) for y in n["angkatan"])} ditautkan' if n.get('angkatan') else '') + '.')
    if terapkan:
        messages.success(request, f'Impor berhasil. Tersimpan {body} Status: Approved.')
    else:
        messages.success(request, f'Periksa lolos. Belum ada yang disimpan. Berkas ini akan menyimpan {body}')
    for text in result['warnings']:
        messages.warning(request, f'Peringatan: {text}')
    if terapkan:
        return redirect('curriculum_detail', pk=result['curriculum'].pk)
    return redirect('curriculum_list')


@login_required
@require_POST
def target_import(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    if not request.user.is_superuser and cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    try:
        terapkan = _action(request)
        f = _upload(request)
        result = import_target_workbook(request.user, cur.pk, f.read(), f.name, terapkan=terapkan)
    except ValidationError as exc:
        _rejected(request, exc)
        return redirect('curriculum_detail', pk=cur.pk)
    body = f'{result["count"]} target CPL untuk periode {", ".join(result["periods"])}.'
    if terapkan:
        messages.success(request, f'Impor berhasil. Tersimpan {body}')
    else:
        messages.success(request, f'Periksa lolos. Belum ada yang disimpan. Berkas ini akan menyimpan {body}')
    return redirect('curriculum_detail', pk=cur.pk)


@login_required
def curriculum_edit(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    if cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    data = request.POST if request.method == 'POST' else None
    form = CurriculumEditForm(data, initial={'total_points': cur.total_points})
    groups = edit_formsets(cur, data)
    if request.method == 'POST':
        valid = form.is_valid()
        for group in groups:
            valid = group['forms'].is_valid() and valid
        if valid:
            tables = {g['sheet']: [f.cleaned_data for f in g['forms'] if f.cleaned_data and not f.cleaned_data.get('DELETE')] for g in groups}
            try:
                result = save_curriculum_revision(request.user, cur.pk, form.cleaned_data['total_points'], tables)
            except ValidationError as exc:
                for error in exc.messages:
                    form.add_error(None, error)
            except IntegrityError:
                form.add_error(None, 'Data berubah saat disimpan. Periksa kembali lalu simpan ulang.')
            else:
                messages.success(request, f'Perubahan tersimpan sebagai {cur.code} versi {result["version"]}. Versi sebelumnya tetap tersimpan. Tetapkan target CPL dan tautkan angkatan untuk versi baru ini.')
                for warning in result['warnings']:
                    messages.warning(request, warning)
                return redirect('curriculum_detail', pk=result['curriculum'].pk)
    return render(request, 'obe/curriculum_edit.html', {'cur': cur, 'form': form, 'groups': groups})


@login_required
@require_POST
def curriculum_cohort(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    if cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    form = CohortLinkForm(request.POST)
    if form.is_valid():
        try:
            cohort, changed = link_cohort(request.user, cur.pk, form.cleaned_data['entry_year'])
        except ValidationError as exc:
            for error in exc.messages:
                messages.error(request, error)
        except IntegrityError:
            messages.error(request, 'Data angkatan berubah saat disimpan. Muat ulang dan periksa tautannya.')
        else:
            messages.success(request, f'Angkatan {cohort.entry_year} {"berhasil ditautkan" if changed else "sudah tertaut"} ke {cur.code} versi {cur.version}.')
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
    return redirect('curriculum_detail', pk=cur.pk)


@login_required
def basic_template(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    if not request.user.is_superuser and cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    safe = ''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in f'{cur.code}-v{cur.version}')
    return _download(build_basic_template(cur), f'template-data-akademik-kelas-{safe}.xlsx')


@login_required
@require_POST
def basic_import(request, pk):
    cur = _curriculum_or_404(request.user, pk)
    if not request.user.is_superuser and cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    try:
        terapkan = _action(request)
        f = _upload(request)
        result = import_basic_workbook(request.user, cur.pk, f.read(), f.name, terapkan=terapkan)
    except ValidationError as exc:
        _rejected(request, exc)
        return redirect('curriculum_detail', pk=cur.pk)
    labels = {'mahasiswa': 'mahasiswa', 'kelas': 'kelas', 'pengampu': 'penugasan pengampu',
              'peserta': 'peserta kelas', 'perwalian': 'perwalian'}
    body = '; '.join(f'{labels[k]} {v["baru"]} baru' + (f' ({v["sudah_ada"]} sudah ada)' if v['sudah_ada'] else '')
                     for k, v in result['counts'].items() if v['baru'] or v['sudah_ada'])
    if terapkan:
        messages.success(request, f'Impor berhasil. Tersimpan: {body}.')
    else:
        messages.success(request, f'Periksa lolos. Belum ada yang disimpan. Berkas ini akan menyimpan: {body}.')
    return redirect('curriculum_detail', pk=cur.pk)


@login_required
@require_POST
def workbook_convert(request):
    """Workbook asesmen prodi → satu template Kerangka + Data Akademik yang sudah terisi. Tidak menyimpan apa pun."""
    programs = Program.objects.filter(pk__in=_kaprodi_programs(request.user)) if not request.user.is_superuser else Program.objects.all()
    program = programs.filter(pk=request.POST.get('program', '')).first()
    if program is None:
        raise PermissionDenied
    try:
        f = request.FILES.get('berkas')
        if not f:
            raise ValidationError('Pilih berkas workbook asesmen lebih dulu.')
        if not f.name.lower().endswith('.xlsx'):
            raise ValidationError('Berkas harus berformat .xlsx.')
        data, summary = build_conversion(parse_upload(f.read()), program)
    except ValidationError as exc:
        messages.error(request, 'Konversi gagal. ' + ' '.join(exc.messages))
        return redirect('curriculum_list')
    return _download(data, f'kerangka-dan-data-akademik-angkatan-{summary["year"]}.xlsx')


@login_required
def target_edit(request, pk):
    from .kaprodi_edit import update_targets
    cur = _curriculum_or_404(request.user, pk)
    if not request.user.is_superuser and cur.program_id not in _kaprodi_programs(request.user):
        raise PermissionDenied
    targets = list(OutcomeTarget.objects.filter(cpl__curriculum=cur).select_related('cpl', 'period', 'set_by')
                   .order_by('period__starts_on', 'cpl__code'))
    reason = ''
    if request.method == 'POST':
        reason = request.POST.get('alasan', '')
        changes = {t.pk: (request.POST.get(f'ambang_{t.pk}', ''), request.POST.get(f'target_{t.pk}', '')) for t in targets}
        try:
            count = update_targets(request.user, cur.pk, changes, reason)
        except ValidationError as exc:
            for text in exc.messages:
                messages.error(request, text)
            for t in targets:
                t.threshold, t.target_percent = changes[t.pk]
        else:
            messages.success(request, f'{count} target CPL diperbarui. Nilai lama tercatat di log audit.')
            return redirect('curriculum_detail', pk=cur.pk)
    return render(request, 'obe/target_edit.html', {'cur': cur, 'targets': targets, 'reason': reason})
