from pathlib import Path

from django.conf import settings
from django.test import Client, override_settings
from django.urls import reverse

from core.testing import ClinicTestCase

API_ENDPOINTS = ("transcribe_audio", "extract_from_transcript", "extract_patient_from_transcript")


@override_settings(OPENAI_API_KEY="", ELEVENLABS_API_KEY="")
class CsrfTests(ClinicTestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.doctor)

    def csrf_token(self):
        self.client.get(reverse("patient_create"))
        return self.client.cookies["csrftoken"].value

    def test_api_calls_without_a_token_are_refused(self):
        for name in API_ENDPOINTS:
            with self.subTest(endpoint=name):
                response = self.client.post(reverse(name), data="{}", content_type="application/json")
                self.assertEqual(response.status_code, 403)

    def test_api_calls_with_a_token_pass_the_csrf_check(self):
        token = self.csrf_token()
        for name in API_ENDPOINTS:
            with self.subTest(endpoint=name):
                response = self.client.post(
                    reverse(name), data="{}", content_type="application/json", HTTP_X_CSRFTOKEN=token
                )
                self.assertNotEqual(response.status_code, 403)

    def test_no_view_switches_csrf_protection_off(self):
        for app in ("accounts", "appointments", "core", "patients", "protocols"):
            for path in (Path(settings.BASE_DIR) / app).rglob("*.py"):
                if "migrations" in path.parts or "tests" in path.parts:
                    continue
                self.assertNotIn("csrf_exempt", path.read_text(), str(path))
