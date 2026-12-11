from django.urls import reverse

from core.test_cases import ClinicTestCase
from patients.tests.factories import make_patient

from appointments.tests.factories import make_appointment


class AppointmentPageTests(ClinicTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.patient = make_patient()
        cls.appointment = make_appointment(cls.patient)

    def setUp(self):
        self.login(self.receptionist)

    def test_every_appointment_page_opens(self):
        pages = {
            "appointment_list": ({}, "appointments/appointment_list.html"),
            "appointment_create": ({}, "appointments/appointment_form.html"),
            "appointment_edit": ({"pk": self.appointment.pk}, "appointments/appointment_form.html"),
        }
        for name, (kwargs, template) in pages.items():
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)

    def test_create_page_can_start_from_a_patient(self):
        response = self.client.get(reverse("appointment_create"), {"patient_id": self.patient.pk})
        self.assertContains(response, f'<option value="{self.patient.pk}" selected>')

    def test_list_filters_by_doctor(self):
        other = make_appointment(self.patient, shifokor="Dr. Zilola Rahmonova")
        response = self.client.get(reverse("appointment_list"), {"q": "Rahmonova"})
        self.assertContains(response, reverse("appointment_edit", kwargs={"pk": other.pk}))
        self.assertNotContains(response, reverse("appointment_edit", kwargs={"pk": self.appointment.pk}))

    def test_list_filters_by_status(self):
        done = make_appointment(self.patient, holat="yakunlangan")
        response = self.client.get(reverse("appointment_list"), {"holat": "yakunlangan"})
        self.assertContains(response, reverse("appointment_edit", kwargs={"pk": done.pk}))
        self.assertNotContains(response, reverse("appointment_edit", kwargs={"pk": self.appointment.pk}))

    def test_list_shows_status_counts(self):
        make_appointment(self.patient, holat="kelmagan")
        response = self.client.get(reverse("appointment_list"))
        self.assertEqual(response.context["counts"]["all"], 2)
        self.assertEqual(response.context["counts"]["rejalashtirilgan"], 1)
        self.assertEqual(response.context["counts"]["kelmagan"], 1)

    def test_unknown_record_returns_404(self):
        response = self.client.get(reverse("appointment_edit", kwargs={"pk": 999999}))
        self.assertEqual(response.status_code, 404)
