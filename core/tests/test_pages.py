from django.test import TestCase
from django.urls import reverse

from patients.tests.factories import make_patient


class CorePageTests(TestCase):
    def test_root_redirects_to_dashboard(self):
        response = self.client.get("/")
        self.assertRedirects(response, reverse("dashboard"))

    def test_dashboard_opens(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard.html")

    def test_subscriptions_opens(self):
        response = self.client.get(reverse("subscriptions"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "subscriptions.html")
