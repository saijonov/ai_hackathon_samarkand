from django.urls import reverse

from appointments.tests.factories import make_appointment
from core.test_cases import ClinicTestCase
from patients.tests.factories import make_patient
from protocols.tests.factories import make_protocol

MEDICAL_ONLY = {"protocol_list", "protocol_create", "protocol_detail", "health_screening_create"}
ADMIN_ONLY = {"subscriptions"}


class AccessMatrixTests(ClinicTestCase):
    def pages(self):
        patient = make_patient()
        return {
            "dashboard": {},
            "patient_list": {},
            "patient_create": {},
            "patient_detail": {"pk": patient.pk},
            "patient_edit": {"pk": patient.pk},
            "protocol_list": {"pk": patient.pk},
            "protocol_create": {"pk": patient.pk},
            "protocol_detail": {"pk": make_protocol(patient).pk},
            "health_screening_create": {"pk": patient.pk},
            "appointment_list": {},
            "appointment_create": {},
            "appointment_edit": {"pk": make_appointment(patient).pk},
            "subscriptions": {},
            "password_change": {},
        }

    def assertPagesOpen(self, allowed):
        for name, kwargs in self.pages().items():
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                if name in allowed:
                    self.assertEqual(response.status_code, 403)
                else:
                    self.assertEqual(response.status_code, 200)

    def test_anonymous_visitors_are_sent_to_login(self):
        for name, kwargs in self.pages().items():
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith("/accounts/login/"))

    def test_receptionist_sees_front_desk_pages_only(self):
        self.login(self.receptionist)
        self.assertPagesOpen(MEDICAL_ONLY | ADMIN_ONLY)

    def test_doctor_sees_medical_pages(self):
        self.login(self.doctor)
        self.assertPagesOpen(ADMIN_ONLY)

    def test_admin_sees_everything(self):
        self.login(self.admin)
        self.assertPagesOpen(set())

    def test_forbidden_page_shows_a_styled_error(self):
        self.login(self.receptionist)
        patient = make_patient()
        response = self.client.get(reverse("protocol_create", kwargs={"pk": patient.pk}))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "403.html")

    def test_anonymous_api_calls_are_sent_to_login(self):
        endpoints = ["transcribe_audio", "extract_from_transcript", "extract_patient_from_transcript", "get_protocol_schema"]
        for name in endpoints:
            with self.subTest(endpoint=name):
                response = self.client.post(reverse(name), {}, content_type="application/json")
                self.assertEqual(response.status_code, 302)

    def test_receptionist_cannot_use_medical_endpoints(self):
        self.login(self.receptionist)
        for name in ("transcribe_audio", "extract_from_transcript", "get_protocol_schema"):
            with self.subTest(endpoint=name):
                response = self.client.post(reverse(name), {}, content_type="application/json")
                self.assertEqual(response.status_code, 403)


class SidebarTests(ClinicTestCase):
    def test_sidebar_shows_the_signed_in_user(self):
        self.login(self.doctor)
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Botir Tursunov")
        self.assertContains(response, reverse("logout"))
        self.assertNotContains(response, "Dr. Shifokor")

    def test_receptionist_navigation_hides_admin_pages(self):
        self.login(self.receptionist)
        response = self.client.get(reverse("dashboard"))
        self.assertNotContains(response, reverse("subscriptions"))

    def test_admin_navigation_links_to_the_subscription_page(self):
        self.login(self.admin)
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, reverse("subscriptions"))
