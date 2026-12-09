"""Browser forms reuse the existing workbook validation and write services."""
import hashlib
import io
import json
from decimal import Decimal

from django import forms
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from openpyxl import Workbook, load_workbook

from .dosen_import import (
    RPS_SHEETS, _bytes, approved_course_maps, build_rps_template,
    import_rps_workbook, import_score_workbook, latest_rps, verified_rps,
)
from .models import Assessment, ClassSection, Enrollment, Rps, Score, TeachingAssignment
from .permissions import domain_user, require_role
from .services import audit


def reusable_rps(user, cl):
    """Only classes taught by this actor in this curriculum/course are reusable."""
    candidates=Rps.objects.filter(
        class_ref__curriculum_course=cl.curriculum_course
    ).exclude(class_ref=cl).select_related('class_ref__period').order_by('-class_ref__period__starts_on','class_ref__code','-version')
    if not user.is_superuser:
        candidates=candidates.filter(class_ref_id__in=TeachingAssignment.objects.filter(
            user=domain_user(user)).values('class_ref_id'))
    latest={}
    for rps in candidates:latest.setdefault(rps.class_ref_id,rps)
    return list(latest.values())


class RpsEditForm(forms.Form):
    judul=forms.CharField(label='Judul RPS',max_length=500)
    base=forms.CharField(widget=forms.HiddenInput,required=False)


class MeetingRow(forms.Form):
    minggu=forms.IntegerField(label='Minggu',min_value=1,max_value=16)
    materi=forms.CharField(label='Materi',widget=forms.Textarea(attrs={'rows':2}))
    metode=forms.CharField(label='Metode')
    menit=forms.IntegerField(label='Menit',min_value=1)


class CpmkRow(forms.Form):
    kode=forms.CharField(label='Kode CPMK')
    pernyataan=forms.CharField(label='Pernyataan',widget=forms.Textarea(attrs={'rows':2}))
    ranah_bloom=forms.CharField(label='Ranah Bloom',help_text='Contoh: Cognitive')
    level_bloom=forms.IntegerField(label='Level Bloom',min_value=1,max_value=6)


class CpmkCplRow(forms.Form):
    kode_cpmk=forms.CharField(label='Kode CPMK')
    kode_cpl=forms.ChoiceField(label='CPL yang diizinkan')
    kontribusi=forms.DecimalField(label='Kontribusi',min_value=Decimal('.00000001'),max_digits=20,decimal_places=8)
    alasan=forms.CharField(label='Alasan',required=False)


class AssessmentRow(forms.Form):
    kode=forms.CharField(label='Kode asesmen')
    nama=forms.CharField(label='Nama asesmen')
    jenis=forms.CharField(label='Jenis',help_text='Contoh: Tugas, UTS, UAS')
    bobot=forms.DecimalField(label='Bobot (0–1)',min_value=Decimal('.00000001'),max_value=1,max_digits=20,decimal_places=8)
    skor_maks=forms.DecimalField(label='Skor maksimum',min_value=Decimal('.00000001'),max_digits=20,decimal_places=8)
    batas_waktu=forms.DateTimeField(label='Batas waktu',required=False,
        widget=forms.DateTimeInput(format='%Y-%m-%dT%H:%M',attrs={'type':'datetime-local'}),
        help_text='Kosong: akhir periode kelas.')


class AssessmentCpmkRow(forms.Form):
    kode_asesmen=forms.CharField(label='Kode asesmen')
    kode_cpmk=forms.CharField(label='Kode CPMK')
    bobot=forms.DecimalField(label='Bobot (0–1)',min_value=Decimal('.00000001'),max_value=1,max_digits=20,decimal_places=8)


def rps_state(cl):
    rps=latest_rps(cl.pk)
    return [str(rps.pk),rps.status] if rps else None


def rps_editor(user, cl, data=None, source=None):
    wb=load_workbook(io.BytesIO(build_rps_template(cl,source)),data_only=True)
    token=signing.dumps({'class':cl.pk,'actor':user.pk,'state':rps_state(cl),'source':str(source.pk) if source else None},salt='rps-editor')
    form=RpsEditForm(data,initial={'judul':wb['RPS'].cell(2,1).value,'base':token})
    specs=[('Pertemuan','K-07 · Rencana 16 pertemuan',MeetingRow),
           ('CPMK','K-08 · Rumusan CPMK',CpmkRow),
           ('CPMK_CPL','K-09 · Pemetaan CPMK ke CPL',CpmkCplRow),
           ('Asesmen','K-10 · Asesmen',AssessmentRow),
           ('Asesmen_CPMK','K-10 · Alokasi asesmen ke CPMK',AssessmentCpmkRow)]
    groups=[]
    choices=[('', 'Pilih CPL')]+[(code,f'{code} — {m.cpl.statement}') for code,m in approved_course_maps(cl).items()]
    for sheet,title,row in specs:
        initial=[dict(zip(RPS_SHEETS[sheet],values)) for values in wb[sheet].iter_rows(min_row=2,values_only=True)]
        factory=forms.formset_factory(row,extra=0 if sheet=='Pertemuan' else 1,
            can_delete=sheet!='Pertemuan',max_num=100,validate_max=True,absolute_max=200)
        formset=factory(data,initial=initial,prefix=sheet)
        # Set on the per-instance generated class so empty_form gets the same choices.
        if sheet=='CPMK_CPL':
            formset.form=type('AllowedCplRow',(row,),{'kode_cpl':forms.ChoiceField(label='CPL yang diizinkan',choices=choices)})
        groups.append({'sheet':sheet,'title':title,'forms':formset,'addable':sheet!='Pertemuan'})
    return form,groups


def _read_token(token, salt, user, cl):
    try:state=signing.loads(token,salt=salt)
    except signing.BadSignature:raise ValidationError('Form tidak valid. Buka ulang editor untuk memuat data terbaru.')
    if state.get('class')!=cl.pk or state.get('actor')!=user.pk:
        raise ValidationError('Form bukan milik kelas atau akun ini.')
    return state


@transaction.atomic
def save_rps_edit(user, class_id, form, groups):
    cl=ClassSection.objects.select_for_update().get(pk=class_id)
    actor=require_role(user,['DOSEN_PENGAMPU'],cl.pk)
    state=_read_token(form.cleaned_data['base'],'rps-editor',user,cl)
    if state['state']!=rps_state(cl):
        raise ValidationError('RPS berubah sejak form dibuka. Buka ulang editor sebelum menyimpan; isian Anda tetap ditampilkan di sini.')
    source=state.get('source')
    if source and source not in {str(rps.pk) for rps in reusable_rps(user,cl)}:
        raise ValidationError('RPS sumber tidak lagi tersedia untuk digunakan ulang. Buka ulang editor.')
    tables={'RPS':[{'judul':form.cleaned_data['judul']}]}
    for group in groups:
        tables[group['sheet']]=[row.cleaned_data for row in group['forms'] if row.cleaned_data and not row.cleaned_data.get('DELETE')]
    wb=Workbook();wb.remove(wb.active)
    for sheet,columns in RPS_SHEETS.items():
        ws=wb.create_sheet(sheet);ws.append(columns)
        for row in tables[sheet]:
            values=[]
            for column in columns:
                value=row.get(column)
                if column=='batas_waktu' and value is not None:
                    value=timezone.localtime(value).replace(tzinfo=None)
                values.append(value)
            ws.append(values)
    rps,counts=import_rps_workbook(user,cl.pk,_bytes(wb),'editor-rps.xlsx')
    audit(actor,'EditRPS',{'base':state['state'],'source_rps':source},{'version':rps.version},rps=rps)
    return rps


def score_state(enrollment, rps):
    values=list(Score.objects.filter(enrollment=enrollment,assessment__rps=rps)
        .order_by('assessment_id','attempt').values_list('id','assessment_id','attempt','raw_score','status','rubric_score_total'))
    return hashlib.sha256(json.dumps(values,default=str).encode()).hexdigest()


class ScoreEditForm(forms.Form):
    base=forms.CharField(widget=forms.HiddenInput,required=False)

    def __init__(self,user,enrollment,rps,data=None,**kwargs):
        super().__init__(data,**kwargs)
        self.initial['base']=signing.dumps({'class':enrollment.class_ref_id,'actor':user.pk,
            'enrollment':enrollment.pk,'rps':str(rps.pk),'state':score_state(enrollment,rps)},salt='score-editor')
        latest={}
        for score in Score.objects.filter(enrollment=enrollment,assessment__rps=rps).order_by('attempt'):
            latest[score.assessment_id]=score
        self.assessments=list(Assessment.objects.filter(rps=rps,status='Published').order_by('code'))
        for index,a in enumerate(self.assessments):
            score=latest.get(a.pk);locked=bool(score and score.status=='Released')
            name=f'score_{index}'
            self.fields[name]=forms.DecimalField(label=f'{a.code} · {a.name}',required=False,
                min_value=0,max_value=a.max_score,max_digits=20,decimal_places=8,disabled=locked,
                help_text='Released · terkunci' if locked else f'Skor 0–{a.max_score.normalize():f} · simpan sebagai Draft')
            self.initial[name]=score.raw_score if score else None


@transaction.atomic
def save_score_edit(user, class_id, enrollment_id, form):
    cl=ClassSection.objects.select_for_update().get(pk=class_id)
    actor=require_role(user,['DOSEN_PENGAMPU'],cl.pk)
    enrollment=Enrollment.objects.get(pk=enrollment_id,class_ref=cl)
    rps=verified_rps(cl.pk)
    state=_read_token(form.cleaned_data['base'],'score-editor',user,cl)
    if (state.get('enrollment')!=enrollment.pk or not rps or state.get('rps')!=str(rps.pk)
            or state.get('state')!=score_state(enrollment,rps)):
        raise ValidationError('Nilai atau RPS berubah sejak form dibuka. Buka ulang editor sebelum menyimpan.')
    editable=[(i,a) for i,a in enumerate(form.assessments) if not form.fields[f'score_{i}'].disabled]
    wb=Workbook();ws=wb.active;ws.title='Nilai'
    ws.append(['nim']+[a.code for _,a in editable])
    ws.append([enrollment.student.nim]+[form.cleaned_data[f'score_{i}'] for i,_ in editable])
    counts=import_score_workbook(user,cl.pk,_bytes(wb),'editor-nilai.xlsx')
    audit(actor,'EditScores',{'enrollment':enrollment.pk,'state':state['state']},
          {'state':score_state(enrollment,rps),'counts':counts},rps=rps)
    return counts
