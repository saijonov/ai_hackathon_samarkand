from datetime import timedelta

from django.utils import timezone

from accounts.models import User
from clinics.models import Clinic
from patients.models import Appointment, Patient, Protocol


def make_clinic(**overrides):
    fields = {"nomi": "Shifo klinika", "telefon": "+998 71 200 00 00"}
    fields.update(overrides)
    return Clinic.objects.create(**fields)


def make_user(clinic=None, role=User.Rol.SHIFOKOR, **overrides):
    fields = {
        "username": "dilshod",
        "ism": "Dilshod Mahmudov",
        "rol": role,
        "klinika": clinic if clinic is not None else make_clinic(),
    }
    fields.update(overrides)
    return User.objects.create_user(password="parol123", **fields)


def make_patient(**overrides):
    fields = {
        "ism": "Dilnoza Usmonova",
        "yosh": 41,
        "jins": "A",
        "telefon": "+998 93 110 22 33",
    }
    fields.update(overrides)
    return Patient.objects.create(**fields)


def make_appointment(patient=None, when=None, **overrides):
    fields = {
        "bemor": patient or make_patient(),
        "uchrashuv_sanasi": when or timezone.now() + timedelta(days=1),
        "shifokor": "Dr. Botir Tursunov",
        "bolim": "terapiya",
    }
    fields.update(overrides)
    return Appointment.objects.create(**fields)


def make_protocol(patient=None, **overrides):
    fields = {"bemor": patient or make_patient(), "protocol_type": "diabetes"}
    fields.update(overrides)
    return Protocol.objects.create(**fields)
