from django.core.exceptions import PermissionDenied
from .permissions import privileged

def access(request):
    can_cqi=False
    if request.user.is_authenticated:
        try:can_cqi=privileged(request.user)
        except PermissionDenied:pass
    return {'can_cqi':can_cqi}
