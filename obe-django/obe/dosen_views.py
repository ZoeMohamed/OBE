"""Scoped browser editors for the existing Dosen workflow."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .dosen_forms import reusable_rps, rps_editor, save_rps_edit, ScoreEditForm, save_score_edit
from .dosen_import import approved_course_maps, latest_rps, verified_rps
from .models import Enrollment
from .permissions import class_pages_for, require_role


def _teaching_class(request, pk):
    cl=get_object_or_404(class_pages_for(request.user).select_related(
        'period','curriculum_course__course','curriculum_course__curriculum'),pk=pk)
    require_role(request.user,['DOSEN_PENGAMPU'],cl.pk)
    return cl


@login_required
@require_http_methods(['GET','POST'])
def rps_edit(request, pk):
    cl=_teaching_class(request,pk)
    current=latest_rps(pk)
    if current and current.status=='Submitted':
        messages.error(request,'RPS sedang menunggu verifikasi GPM. Editor tersedia setelah diverifikasi atau dikembalikan.')
        return redirect('class_detail',pk=pk)
    sources=reusable_rps(request.user,cl)
    source_id=request.GET.get('source','')
    source=next((r for r in sources if str(r.pk)==source_id),None)
    if source_id and source is None:
        from django.http import Http404
        raise Http404
    form,groups=rps_editor(request.user,cl,request.POST if request.method=='POST' else None,source)
    if request.method=='POST':
        valid=[form.is_valid()]+[g['forms'].is_valid() for g in groups]
        if all(valid):
            try:
                rps=save_rps_edit(request.user,pk,form,groups)
            except ValidationError as exc:form.add_error(None,exc)
            except IntegrityError:form.add_error(None,'Data berubah atau tidak valid. Periksa isian dan buka ulang editor sebelum mencoba lagi.')
            else:
                messages.success(request,f'RPS versi {rps.version} tersimpan sebagai Draft. Periksa isinya, lalu ajukan kepada GPM.')
                return redirect('class_detail',pk=pk)
    return render(request,'obe/rps_edit.html',{'cl':cl,'current':current,'form':form,'groups':groups,
        'sources':sources,'source':source,'allowed':approved_course_maps(cl).values(),
        'has_errors':request.method=='POST'})


@login_required
@require_http_methods(['GET','POST'])
def score_edit(request, pk):
    cl=_teaching_class(request,pk)
    rps=verified_rps(pk)
    if not rps:
        messages.error(request,'Nilai baru dapat diisi setelah RPS diverifikasi.')
        return redirect('class_detail',pk=pk)
    enrollments=Enrollment.objects.filter(class_ref=cl).select_related('student__user').order_by('student__nim')
    selected=request.GET.get('peserta','')
    enrollment=get_object_or_404(enrollments,pk=selected) if selected else enrollments.first()
    form=ScoreEditForm(request.user,enrollment,rps,request.POST if request.method=='POST' else None) if enrollment else None
    if request.method=='POST' and form and form.is_valid():
        try:counts=save_score_edit(request.user,pk,enrollment.pk,form)
        except ValidationError as exc:form.add_error(None,exc)
        except IntegrityError:form.add_error(None,'Nilai berubah atau tidak valid. Buka ulang editor sebelum mencoba lagi.')
        else:
            messages.success(request,f'Nilai {enrollment.student.nim} tersimpan sebagai Draft: {counts["baru"]} baru, {counts["diperbarui"]} diperbarui. Rilis dilakukan dari halaman kelas.')
            return redirect(request.get_full_path())
    return render(request,'obe/score_edit.html',{'cl':cl,'rps':rps,'form':form,'enrollments':enrollments,
        'enrollment':enrollment,'editable':bool(form and any(not f.disabled for name,f in form.fields.items() if name!='base'))})
