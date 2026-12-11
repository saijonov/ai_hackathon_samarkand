from datetime import timedelta

from django.utils import timezone

from patients.tests.factories import make_patient

from appointments.models import Appointment


def make_appointment(patient=None, when=None, **overrides):
    fields = {
        "bemor": patient or make_patient(),
        "uchrashuv_sanasi": when or timezone.now() + timedelta(days=1),
        "shifokor": "Dr. Botir Tursunov",
        "bolim": "terapiya",
    }
    fields.update(overrides)
    return Appointment.objects.create(**fields)
