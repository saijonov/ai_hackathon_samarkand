from datetime import timedelta

from django.utils import timezone

from patients.models import Appointment, Patient, Protocol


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
