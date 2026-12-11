from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from accounts.models import User
from clinics.models import Clinic


def run(*args, **options):
    out = StringIO()
    call_command("createclinic", *args, stdout=out, **options)
    return out.getvalue()


class CreateClinicTests(TestCase):
    def test_creates_clinic_and_its_administrator(self):
        output = run("Shifo klinika", "aziza", "Aziza Yusupova", password="demo1234")

        clinic = Clinic.objects.get(nomi="Shifo klinika")
        admin = User.objects.get(username="aziza")
        self.assertEqual(admin.klinika, clinic)
        self.assertEqual(admin.rol, User.Rol.ADMIN)
        self.assertTrue(admin.check_password("demo1234"))
        self.assertIn("Shifo klinika", output)
        self.assertIn("aziza", output)

    def test_taken_login_is_refused_and_nothing_is_created(self):
        run("Shifo klinika", "aziza", "Aziza Yusupova", password="demo1234")

        with self.assertRaises(CommandError):
            run("Boshqa klinika", "aziza", "Dilnoza Hasanova", password="demo1234")
        self.assertEqual(Clinic.objects.count(), 1)

    def test_generates_a_password_when_none_is_given(self):
        output = run("Shifo klinika", "aziza", "Aziza Yusupova")

        password = next(line for line in output.splitlines() if line.startswith("Parol:")).split("Parol:")[1].strip()
        self.assertTrue(User.objects.get(username="aziza").check_password(password))
