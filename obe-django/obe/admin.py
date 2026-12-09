from django.apps import apps
from django.contrib import admin, messages
from django import forms
from django.core.exceptions import ValidationError, PermissionDenied
from .models import *
from . import services

admin.site.site_header='OBE · Pengelolaan Data'
admin.site.site_title='OBE Admin'
admin.site.index_title='Struktur, pembelajaran, hasil, dan mutu'

IMMUTABLE={
    'achievement','achievement_source','achievement_member','calculation_run',
    'audit_log','approval','json_document','ai_usage','ai_suggestion','session','job_run',
    'imported_dataset','imported_course_cpl_map','imported_course_result',
    'imported_cpl_measurement','imported_cpl_source',
}
VERSIONED={'curriculum','cpl','cpmk','course_cpl_map','cpmk_cpl_map','rps','rubric','formula_policy','outcome_target'}

def execute_action(admin_obj, request, queryset, service):
    for item in queryset:
        try:
            result=service(request.user,item.pk)
            admin_obj.message_user(request,f'{item}: berhasil'+(f' — run {result.pk}' if result else ''),messages.SUCCESS)
        except (ValidationError,PermissionDenied) as exc:
            admin_obj.message_user(request,f'{item}: {exc}',messages.ERROR)

@admin.action(description='Verifikasi RPS Submitted (cek mapping + rubrik)')
def verify(modeladmin,request,queryset):execute_action(modeladmin,request,queryset,services.verify_rps)

@admin.action(description='Rilis nilai Draft (cek rubrik + kelas)')
def release(modeladmin,request,queryset):execute_action(modeladmin,request,queryset,services.release_score)

@admin.action(description='Hitung capaian kelas: buat snapshot baru')
def recalc(modeladmin,request,queryset):execute_action(modeladmin,request,queryset,services.calculate_class)

@admin.action(description='Tutup CQI setelah evidence + verifikasi efektif')
def close(modeladmin,request,queryset):execute_action(modeladmin,request,queryset,services.close_cqi)

class DomainForm(forms.ModelForm):
    def clean(self):
        cleaned=super().clean()
        table=self._meta.model._meta.verbose_name
        status=cleaned.get('status')
        if table=='score' and status!='Draft':raise forms.ValidationError('Simpan sebagai Draft, lalu gunakan aksi Rilis nilai Draft.')
        if table=='rps' and status=='Verified':raise forms.ValidationError('Simpan sebagai Submitted, lalu gunakan aksi Verifikasi RPS.')
        if table=='cqi' and status=='Closed':raise forms.ValidationError('Gunakan aksi Tutup CQI setelah bukti dan verifikasi tersedia.')
        return cleaned

class DomainAdmin(admin.ModelAdmin):
    form=DomainForm
    list_per_page=40
    def has_module_permission(self,request):return request.user.is_superuser
    def has_view_permission(self,request,obj=None):return request.user.is_superuser
    def frozen(self,obj):
        table=self.model._meta.verbose_name
        if table in IMMUTABLE:return True
        if obj and table in VERSIONED and (getattr(obj,'status',None) in ['Approved','Active','Verified','Published'] or table in ['formula_policy','outcome_target']):return True
        if obj and table=='score' and obj.status=='Released':return True
        if obj and table=='rubric_score' and obj.score.status=='Released':return True
        if obj and table=='cqi' and obj.status=='Closed':return True
        return False
    def has_add_permission(self,request):return request.user.is_superuser and self.model._meta.verbose_name not in IMMUTABLE
    def has_change_permission(self,request,obj=None):return request.user.is_superuser and not self.frozen(obj)
    def has_delete_permission(self,request,obj=None):return False
    def get_readonly_fields(self,request,obj=None):
        if obj and self.frozen(obj):return [f.name for f in self.model._meta.fields]
        table=self.model._meta.verbose_name
        if table=='rps':return ['verified_by','verified_at']
        if table=='score':return ['released_at']
        if table=='cqi':return ['closed_at']
        return []
    def save_model(self,request,obj,form,change):
        table=obj._meta.verbose_name
        if table=='score' and obj.status!='Draft':raise ValidationError('Gunakan aksi Rilis nilai Draft.')
        if table=='rps' and obj.status=='Verified':raise ValidationError('Gunakan aksi Verifikasi RPS.')
        if table=='cqi' and obj.status=='Closed':raise ValidationError('Gunakan aksi Tutup CQI.')
        obj.full_clean();super().save_model(request,obj,form,change)

for model in apps.get_app_config('obe').get_models():
    if model is LoginProfile:
        admin.site.register(model)
        continue
    fields=[f.name for f in model._meta.fields]
    display=['id']+[f for f in ['code','name','status','scope','value','decision','version'] if f in fields]
    search=['id']+[f for f in ['code','name','statement','nim','email'] if f in fields]
    actions={'rps':[verify],'score':[release],'class_section':[recalc],'cqi':[close]}.get(model._meta.verbose_name,[])
    attrs={'list_display':display,'search_fields':search,'raw_id_fields':[f.name for f in model._meta.fields if f.is_relation], 'actions':actions}
    if 'status' in fields:attrs['list_filter']=['status']
    admin.site.register(model,type(model.__name__+'Admin',(DomainAdmin,),attrs))
