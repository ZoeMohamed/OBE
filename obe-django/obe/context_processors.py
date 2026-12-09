from django.core.exceptions import PermissionDenied
from .permissions import privileged, role_programs

def access(request):
    can_cqi=can_curriculum=False
    if request.user.is_authenticated:
        try:can_cqi=privileged(request.user)
        except PermissionDenied:pass
        # Menu Kurikulum: superuser, Kaprodi, dan GPM.
        try:can_curriculum=request.user.is_superuser or role_programs(request.user,['KAPRODI','GPM']).exists()
        except PermissionDenied:pass
    return {'can_cqi':can_cqi,'can_curriculum':can_curriculum}
