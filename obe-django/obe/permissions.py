from django.core.exceptions import PermissionDenied
from django.utils import timezone
from .models import *

def domain_user(user):
    try:return user.loginprofile.domain_user
    except LoginProfile.DoesNotExist:raise PermissionDenied('Akun belum ditautkan ke identitas OBE.')

def role_programs(user, codes):
    if user.is_superuser:return Program.objects.values_list('id',flat=True)
    return UserRole.objects.filter(user=domain_user(user),role__code__in=codes).values_list('program_id',flat=True)

def privileged(user):
    return user.is_superuser or UserRole.objects.filter(user=domain_user(user),role__code__in=['KAPRODI','GPM','DOSEN_PENGAMPU']).exists()

def classes_for(user):
    if user.is_superuser:return ClassSection.objects.all()
    du=domain_user(user)
    program_ids=role_programs(user,['KAPRODI','GPM'])
    taught=TeachingAssignment.objects.filter(user=du).values_list('class_ref_id',flat=True)
    students=student_ids(user)
    enrolled=Enrollment.objects.filter(student_id__in=students).values_list('class_ref_id',flat=True)
    return ClassSection.objects.filter(Q(curriculum_course__curriculum__program_id__in=program_ids)|Q(id__in=taught)|Q(id__in=enrolled)).distinct()

def class_pages_for(user):
    """Halaman kelas dan RPS (Perkuliahan): Kaprodi/GPM untuk programnya, dosen untuk kelas yang diampu,
    mahasiswa untuk kelasnya sendiri. Dosen Wali tidak membuka RPS (bimbingan 10 Des 2026, K15);
    capaian mahasiswa bimbingan tetap terbaca lewat classes_for/achievements_for."""
    if user.is_superuser:return ClassSection.objects.all()
    du=domain_user(user)
    program_ids=role_programs(user,['KAPRODI','GPM'])
    taught=TeachingAssignment.objects.filter(user=du).values_list('class_ref_id',flat=True)
    own=Enrollment.objects.filter(student__user=du).values_list('class_ref_id',flat=True)
    return ClassSection.objects.filter(Q(curriculum_course__curriculum__program_id__in=program_ids)|Q(id__in=taught)|Q(id__in=own)).distinct()

def student_ids(user):
    if user.is_superuser:return Student.objects.values_list('id',flat=True)
    du=domain_user(user);today=timezone.localdate()
    advised=StudentAdvisor.objects.filter(advisor=du,starts_on__lte=today).filter(Q(ends_on__isnull=True)|Q(ends_on__gte=today)).values_list('student_id',flat=True)
    return Student.objects.filter(Q(user=du)|Q(id__in=advised)).values_list('id',flat=True)

def students_for(user):
    """Students visible to an authenticated user, scoped by their academic role."""
    if user.is_superuser:return Student.objects.all()
    du=domain_user(user);today=timezone.localdate()
    program_ids=role_programs(user,['KAPRODI','GPM'])
    taught_classes=TeachingAssignment.objects.filter(user=du).values_list('class_ref_id',flat=True)
    taught_students=Enrollment.objects.filter(class_ref_id__in=taught_classes).values_list('student_id',flat=True)
    advised=StudentAdvisor.objects.filter(advisor=du,starts_on__lte=today).filter(Q(ends_on__isnull=True)|Q(ends_on__gte=today)).values_list('student_id',flat=True)
    return Student.objects.filter(
        Q(cohort__program_id__in=program_ids)|Q(id__in=taught_students)|Q(id__in=advised)|Q(user=du)
    ).distinct()

def achievements_for(user):
    qs=Achievement.objects.filter(run__class_ref_id__in=classes_for(user).values('id'))
    if user.is_superuser:return qs
    du=domain_user(user)
    full=ClassSection.objects.filter(Q(curriculum_course__curriculum__program_id__in=role_programs(user,['KAPRODI','GPM']))|Q(id__in=TeachingAssignment.objects.filter(user=du).values('class_ref_id'))).values('id')
    return qs.filter(Q(run__class_ref_id__in=full)|Q(scope='Student',student_id__in=student_ids(user)))

def require_role(user,codes,class_ref_id=None):
    du=domain_user(user)
    if user.is_superuser:return du
    qs=UserRole.objects.filter(user=du,role__code__in=codes)
    if class_ref_id:
        cl=ClassSection.objects.get(pk=class_ref_id)
        qs=qs.filter(program_id=cl.curriculum_course.curriculum.program_id)
        if codes==['DOSEN_PENGAMPU'] and not TeachingAssignment.objects.filter(user=du,class_ref_id=class_ref_id).exists():raise PermissionDenied
    if not qs.exists():raise PermissionDenied
    return du

def role_codes(user):
    """Kode peran pengguna (KAPRODI, DOSEN_PENGAMPU, ...); dipakai menu dan beranda."""
    if user.is_superuser:return {'KAPRODI','GPM','DOSEN_PENGAMPU','DOSEN_WALI'}
    try:du=domain_user(user)
    except PermissionDenied:return set()
    return set(UserRole.objects.filter(user=du).values_list('role__code',flat=True))
