from django.test import TestCase
from django.urls import reverse

from patients.tests.factories import make_appointment, make_patient, make_protocol


class PageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = make_patient()
        cls.appointment = make_appointment(cls.patient)
        cls.protocol = make_protocol(cls.patient)

    def test_every_page_opens(self):
        pages = {
            "dashboard": ({}, "dashboard.html"),
            "patient_list": ({}, "patients/patient_list.html"),
            "patient_create": ({}, "patients/patient_form.html"),
            "patient_detail": ({"pk": self.patient.pk}, "patients/patient_detail.html"),
            "patient_edit": ({"pk": self.patient.pk}, "patients/patient_form.html"),
            "health_screening_create": ({"pk": self.patient.pk}, "patients/screening_form.html"),
            "protocol_list": ({"pk": self.patient.pk}, "protocols/protocol_list.html"),
            "protocol_create": ({"pk": self.patient.pk}, "protocols/protocol_form.html"),
            "protocol_detail": ({"pk": self.protocol.pk}, "protocols/protocol_detail.html"),
            "appointment_list": ({}, "appointments/appointment_list.html"),
            "appointment_create": ({}, "appointments/appointment_form.html"),
            "appointment_edit": ({"pk": self.appointment.pk}, "appointments/appointment_form.html"),
            "subscriptions": ({}, "subscriptions.html"),
        }
        for name, (kwargs, template) in pages.items():
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)

    def test_root_redirects_to_dashboard(self):
        response = self.client.get("/")
        self.assertRedirects(response, reverse("dashboard"))

    def test_patient_detail_shows_related_records(self):
        response = self.client.get(reverse("patient_detail", kwargs={"pk": self.patient.pk}))
        self.assertContains(response, self.patient.ism)
        self.assertContains(response, reverse("protocol_detail", kwargs={"pk": self.protocol.pk}))
        self.assertContains(response, self.appointment.shifokor)

    def test_patient_list_search_by_name(self):
        response = self.client.get(reverse("patient_list"), {"q": "usmonova"})
        self.assertContains(response, self.patient.ism)
        response = self.client.get(reverse("patient_list"), {"q": "nomatchingname"})
        self.assertNotContains(response, self.patient.ism)

    def test_patient_list_search_by_phone(self):
        response = self.client.get(reverse("patient_list"), {"q": "93 110 22"})
        self.assertContains(response, self.patient.ism)

    def test_appointment_list_filters_by_doctor(self):
        other = make_appointment(self.patient, shifokor="Dr. Zilola Rahmonova")
        response = self.client.get(reverse("appointment_list"), {"q": "Rahmonova"})
        self.assertContains(response, reverse("appointment_edit", kwargs={"pk": other.pk}))
        self.assertNotContains(response, reverse("appointment_edit", kwargs={"pk": self.appointment.pk}))

    def test_appointment_list_filters_by_status(self):
        done = make_appointment(self.patient, holat="yakunlangan")
        response = self.client.get(reverse("appointment_list"), {"holat": "yakunlangan"})
        self.assertContains(response, reverse("appointment_edit", kwargs={"pk": done.pk}))
        self.assertNotContains(response, reverse("appointment_edit", kwargs={"pk": self.appointment.pk}))

    def test_unknown_record_returns_404(self):
        response = self.client.get(reverse("patient_detail", kwargs={"pk": 999999}))
        self.assertEqual(response.status_code, 404)
