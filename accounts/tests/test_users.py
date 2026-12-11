from django.test import TestCase

from accounts.models import User
from clinics.models import Clinic
from patients.tests.factories import make_clinic, make_user


class UserManagerTests(TestCase):
    def test_create_user_stores_a_hashed_password(self):
        user = make_user()
        self.assertTrue(user.check_password("parol123"))
        self.assertNotEqual(user.password, "parol123")
        self.assertFalse(user.is_superuser)

    def test_user_belongs_to_a_clinic(self):
        clinic = make_clinic()
        user = make_user(clinic=clinic)
        self.assertEqual(user.klinika, clinic)
        self.assertEqual(list(clinic.xodimlar.all()), [user])

    def test_create_superuser(self):
        user = User.objects.create_superuser("platforma", "mustahkam123", ism="Platforma ma'muri")
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)
        self.assertEqual(user.rol, User.Rol.ADMIN)
        self.assertIsNone(user.klinika)

    def test_create_user_without_username_fails(self):
        with self.assertRaises(ValueError):
            User.objects.create_user("", ism="Noma'lum")

    def test_user_name_is_used_everywhere(self):
        user = make_user(ism="Zilola Rahmonova")
        self.assertEqual(str(user), "Zilola Rahmonova")
