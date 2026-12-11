from django.test import TestCase

from accounts.models import User
from patients.tests.factories import make_clinic, make_user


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
