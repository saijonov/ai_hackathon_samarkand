from accounts.models import User
from core.permissions import MEDICAL_ROLES


def clinic_staff(clinic):
    return User.objects.filter(klinika=clinic, is_active=True)


def clinic_doctors(clinic):
    return clinic_staff(clinic).filter(rol__in=MEDICAL_ROLES).order_by('ism')
