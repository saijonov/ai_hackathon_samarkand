from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from core.test_cases import ClinicTestCase
from patients.tests.factories import make_clinic, make_user


class LoginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.clinic = make_clinic()
        cls.doctor = make_user(clinic=cls.clinic, username="botir", ism="Botir Tursunov")

    def test_login_page_opens(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registration/login.html")

    def test_login_with_correct_password(self):
        response = self.client.post(reverse("login"), {"username": "botir", "password": "parol123"})
        self.assertRedirects(response, reverse("dashboard"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.doctor.pk)

    def test_login_with_wrong_password(self):
        response = self.client.post(reverse("login"), {"username": "botir", "password": "not-the-password"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Login yoki parol noto")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_inactive_user_cannot_log_in(self):
        make_user(clinic=self.clinic, username="eski", is_active=False)
        response = self.client.post(reverse("login"), {"username": "eski", "password": "parol123"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout(self):
        self.client.force_login(self.doctor)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post(self):
        self.client.force_login(self.doctor)
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)

    def test_logged_in_user_is_sent_to_the_dashboard(self):
        self.client.force_login(self.doctor)
        response = self.client.get(reverse("login"))
        self.assertRedirects(response, reverse("dashboard"))

    def test_platform_manager_is_sent_to_the_admin_site(self):
        User.objects.create_superuser("platforma", "mustahkam123", ism="Platforma ma'muri")
        response = self.client.post(reverse("login"), {"username": "platforma", "password": "mustahkam123"})
        self.assertRedirects(response, reverse("admin:index"))


class PasswordChangeTests(ClinicTestCase):
    def test_page_requires_login(self):
        response = self.client.get(reverse("password_change"))
        self.assertEqual(response.status_code, 302)

    def test_change_password(self):
        self.login(self.doctor)
        response = self.client.post(
            reverse("password_change"),
            {"old_password": "parol123", "new_password1": "yangi-mustahkam1", "new_password2": "yangi-mustahkam1"},
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.doctor.refresh_from_db()
        self.assertTrue(self.doctor.check_password("yangi-mustahkam1"))

    def test_wrong_current_password_is_rejected(self):
        self.login(self.doctor)
        response = self.client.post(
            reverse("password_change"),
            {"old_password": "not-the-password", "new_password1": "yangi-mustahkam1", "new_password2": "yangi-mustahkam1"},
        )
        self.assertEqual(response.status_code, 200)
        self.doctor.refresh_from_db()
        self.assertTrue(self.doctor.check_password("parol123"))
