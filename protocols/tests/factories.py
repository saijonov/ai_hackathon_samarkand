from patients.tests.factories import make_patient

from protocols.models import HealthScreening, Protocol


def make_protocol(patient=None, **overrides):
    fields = {"bemor": patient or make_patient(), "protocol_type": "diabetes"}
    fields.update(overrides)
    return Protocol.objects.create(**fields)


def make_screening(patient=None, **overrides):
    fields = {
        "bemor": patient or make_patient(),
        "qon_bosimi_yuqori": 120,
        "qon_bosimi_past": 80,
        "puls": 72,
        "harorat": 36.6,
    }
    fields.update(overrides)
    return HealthScreening.objects.create(**fields)
