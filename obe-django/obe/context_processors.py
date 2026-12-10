from django.conf import settings
from django.core.exceptions import PermissionDenied
from .models import Student
from .permissions import domain_user, privileged, role_codes, role_programs

STAFF={'KAPRODI','GPM','DOSEN_PENGAMPU','DOSEN_WALI'}

def access(request):
    ctx={'can_cqi':False,'can_curriculum':False,'nav_home':False,'nav_staff':False,'nav_classes':False,'own_nim':None}
    user=request.user
    if not user.is_authenticated:return ctx
    # Menu CQI hanya tampil bila OBE_SHOW_CQI aktif (sementara disembunyikan).
    try:ctx['can_cqi']=settings.OBE_SHOW_CQI and privileged(user)
    except PermissionDenied:pass
    # Menu Kurikulum: superuser, Kaprodi, dan GPM.
    try:ctx['can_curriculum']=user.is_superuser or role_programs(user,['KAPRODI','GPM']).exists()
    except PermissionDenied:pass
    codes=role_codes(user)
    # Beranda berisi tombol fitur hanya untuk Kaprodi (bimbingan 10 Des 2026).
    ctx['nav_home']='KAPRODI' in codes and not user.is_superuser
    # Radar CPL dan Matriks CPL: semua aktor kecuali mahasiswa.
    ctx['nav_staff']=bool(codes & STAFF)
    # Perkuliahan (kelas dan RPS): Kaprodi, GPM, Dosen Pengampu. Dosen Wali tidak.
    ctx['nav_classes']=bool(codes & {'KAPRODI','GPM','DOSEN_PENGAMPU'})
    if not ctx['nav_staff']:
        try:ctx['own_nim']=Student.objects.filter(user=domain_user(user)).values_list('nim',flat=True).first()
        except PermissionDenied:pass
    return ctx
