from django.test import TestCase

from accounts.models import User
from appointments.tests.factories import make_appointment
from patients.tests.factories import make_clinic, make_patient, make_user
from protocols.tests.factories import make_protocol, make_screening


class ClinicTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.clinic = make_clinic()
        cls.admin = make_user(clinic=cls.clinic, role=User.Rol.ADMIN, username="aziza", ism="Aziza Yusupova")
        cls.doctor = make_user(clinic=cls.clinic, role=User.Rol.SHIFOKOR, username="botir", ism="Botir Tursunov")
        cls.receptionist = make_user(
            clinic=cls.clinic, role=User.Rol.RESEPSHEN, username="malika", ism="Malika Ibragimova"
        )

    def login(self, user):
        self.client.force_login(user)

    @classmethod
    def make_patient(cls, **overrides):
        return make_patient(clinic=cls.clinic, **overrides)

    @classmethod
    def make_appointment(cls, patient=None, **overrides):
        return make_appointment(patient or cls.make_patient(), **overrides)

    @classmethod
    def make_protocol(cls, patient=None, **overrides):
        return make_protocol(patient or cls.make_patient(), **overrides)

    @classmethod
    def make_screening(cls, patient=None, **overrides):
        return make_screening(patient or cls.make_patient(), **overrides)
