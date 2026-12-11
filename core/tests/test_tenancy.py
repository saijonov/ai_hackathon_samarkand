from django.urls import reverse

from accounts.models import User
from appointments.tests.factories import make_appointment
from core.testing import ClinicTestCase
from patients.models import Patient
from patients.tests.factories import make_clinic, make_patient, make_user
from protocols.tests.factories import make_protocol


class ClinicIsolationTests(ClinicTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.other_clinic = make_clinic(nomi="Boshqa klinika")
        cls.other_admin = make_user(
            clinic=cls.other_clinic, role=User.Rol.ADMIN, username="dilnoza", ism="Dilnoza Hasanova"
        )
        cls.other_doctor = make_user(
            clinic=cls.other_clinic, role=User.Rol.SHIFOKOR, username="dilnoza2", ism="Dilnoza Hasanova"
        )
        cls.other_patient = make_patient(clinic=cls.other_clinic, ism="Boshqa bemor")
        cls.other_appointment = make_appointment(cls.other_patient)
        cls.other_protocol = make_protocol(cls.other_patient)

    def test_other_clinic_records_are_not_found(self):
        self.login(self.receptionist)
        for name, kwargs in (
            ("patient_detail", {"pk": self.other_patient.pk}),
            ("patient_edit", {"pk": self.other_patient.pk}),
            ("appointment_edit", {"pk": self.other_appointment.pk}),
        ):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name, kwargs=kwargs)).status_code, 404)

    def test_doctor_cannot_open_another_clinic_protocol(self):
        self.login(self.doctor)
        response = self.client.get(reverse("protocol_detail", kwargs={"pk": self.other_protocol.pk}))
        self.assertEqual(response.status_code, 404)

    def test_patient_list_shows_only_this_clinic(self):
        self.login(self.receptionist)
        self.make_patient(ism="Sherzod Nazarov")
        response = self.client.get(reverse("patient_list"))
        self.assertContains(response, "Sherzod Nazarov")
        self.assertNotContains(response, "Boshqa bemor")

    def test_dashboard_counts_only_this_clinic(self):
        self.login(self.receptionist)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["total_patients"], 0)
        self.assertEqual(response.context["today_appointments"], 0)
        self.login(self.other_admin)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["total_patients"], 1)

    def test_new_patient_belongs_to_the_signed_in_clinic(self):
        self.login(self.receptionist)
        self.client.post(
            reverse("patient_create"),
            {"ism": "Jasur Toshmatov", "yosh": "35", "jins": "E", "telefon": "+998 90 123 45 67"},
        )
        patient = self.clinic.bemorlar.get(ism="Jasur Toshmatov")
        self.assertEqual(patient.klinika, self.clinic)

    def test_appointment_cannot_be_booked_for_another_clinic_patient(self):
        self.login(self.receptionist)
        response = self.client.post(
            reverse("appointment_create"),
            {
                "bemor": self.other_patient.pk,
                "uchrashuv_sanasi": "2026-12-12T09:00",
                "shifokor": "Dr. Botir Tursunov",
                "bolim": "terapiya",
            },
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.other_patient.uchrashuvlar.count(), 1)

    def test_status_changes_on_another_clinic_appointment_are_refused(self):
        self.login(self.receptionist)
        for name in ("appointment_complete", "appointment_cancel", "appointment_noshow", "appointment_delete"):
            with self.subTest(action=name):
                response = self.client.post(reverse(name, kwargs={"pk": self.other_appointment.pk}))
                self.assertEqual(response.status_code, 404)
        self.other_appointment.refresh_from_db()
        self.assertEqual(self.other_appointment.holat, "rejalashtirilgan")

    def test_deleting_another_clinic_patient_is_refused(self):
        self.login(self.receptionist)
        response = self.client.post(reverse("patient_delete", kwargs={"pk": self.other_patient.pk}))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Patient.objects.filter(pk=self.other_patient.pk).exists())
