from django.urls import reverse

from appointments.tests.factories import make_appointment
from core.test_cases import ClinicTestCase
from patients.tests.factories import make_patient
from protocols.tests.factories import make_protocol


class PatientPageTests(ClinicTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.patient = make_patient()

    def setUp(self):
        self.login(self.receptionist)

    def test_every_patient_page_opens(self):
        pages = {
            "patient_list": ({}, "patients/patient_list.html"),
            "patient_create": ({}, "patients/patient_form.html"),
            "patient_detail": ({"pk": self.patient.pk}, "patients/patient_detail.html"),
            "patient_edit": ({"pk": self.patient.pk}, "patients/patient_form.html"),
        }
        for name, (kwargs, template) in pages.items():
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)

    def test_patient_detail_shows_related_records(self):
        appointment = make_appointment(self.patient)
        protocol = make_protocol(self.patient)
        response = self.client.get(reverse("patient_detail", kwargs={"pk": self.patient.pk}))
        self.assertContains(response, self.patient.ism)
        self.assertContains(response, reverse("protocol_detail", kwargs={"pk": protocol.pk}))
        self.assertContains(response, appointment.shifokor)

    def test_patient_list_search_by_name(self):
        response = self.client.get(reverse("patient_list"), {"q": "usmonova"})
        self.assertContains(response, self.patient.ism)
        response = self.client.get(reverse("patient_list"), {"q": "nomatchingname"})
        self.assertNotContains(response, self.patient.ism)

    def test_patient_list_search_by_phone(self):
        response = self.client.get(reverse("patient_list"), {"q": "93 110 22"})
        self.assertContains(response, self.patient.ism)

    def test_unknown_record_returns_404(self):
        response = self.client.get(reverse("patient_detail", kwargs={"pk": 999999}))
        self.assertEqual(response.status_code, 404)
