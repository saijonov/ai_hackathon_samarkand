from django.test import TestCase
from django.urls import reverse

from core.test_cases import ClinicTestCase


class CorePageTests(TestCase):
    def test_root_redirects_anonymous_visitors_to_login(self):
        response = self.client.get("/", follow=True)
        self.assertRedirects(response, "/accounts/login/?next=/home/")


class CorePageTestsSignedIn(ClinicTestCase):
    def test_root_redirects_to_dashboard(self):
        self.login(self.receptionist)
        response = self.client.get("/")
        self.assertRedirects(response, reverse("dashboard"))

    def test_dashboard_opens_for_every_role(self):
        for user in (self.admin, self.doctor, self.receptionist):
            with self.subTest(role=user.rol):
                self.client.force_login(user)
                response = self.client.get(reverse("dashboard"))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, "dashboard.html")

    def test_subscriptions_opens_for_the_admin(self):
        self.login(self.admin)
        response = self.client.get(reverse("subscriptions"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "subscriptions.html")
