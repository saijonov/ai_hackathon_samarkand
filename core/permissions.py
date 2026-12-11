from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from accounts.models import User

ALL_ROLES = (User.Rol.ADMIN, User.Rol.SHIFOKOR, User.Rol.RESEPSHEN)
MEDICAL_ROLES = (User.Rol.ADMIN, User.Rol.SHIFOKOR)
ADMIN_ROLES = (User.Rol.ADMIN,)


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if user.klinika_id is None or user.rol not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapped
    return decorator
