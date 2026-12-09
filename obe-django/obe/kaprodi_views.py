"""Halaman menu Kurikulum untuk Kaprodi (baca + impor) dan GPM (baca). K-01..K-06."""
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .kaprodi_import import (
    build_curriculum_template, build_target_template, import_curriculum_workbook,
    import_target_workbook, latest_cpls,
)
from .models import *
from .permissions import role_programs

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
            f'{n["cpl"]} CPL, {n["bobot"]} bobot.')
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
