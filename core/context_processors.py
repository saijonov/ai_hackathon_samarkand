from .permissions import ADMIN_ROLES, MEDICAL_ROLES


def user_access(request):
    user = getattr(request, "user", None)
    signed_in = bool(user and user.is_authenticated and user.klinika_id)
    return {
        "medical_access": signed_in and user.rol in MEDICAL_ROLES,
        "admin_access": signed_in and user.rol in ADMIN_ROLES,
    }
