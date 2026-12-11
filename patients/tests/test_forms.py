from django.urls import reverse

from core.test_cases import ClinicTestCase
from patients.models import Patient
from patients.tests.factories import make_patient


class PatientFormTests(ClinicTestCase):
    def setUp(self):
        self.login(self.receptionist)

    def test_create_patient(self):
        response = self.client.post(
            reverse("patient_create"),
            {
                "ism": "Jasur Toshmatov",
                "yosh": "35",
                "jins": "E",
                "telefon": "+998 90 123 45 67",
                "manzil": "Toshkent sh., Chilonzor tumani",
                "qon_guruhi": "O(I)",
                "allergiyalar": "",
                "gipertoniya": "on",
            },
        )
        patient = Patient.objects.get(ism="Jasur Toshmatov")
        self.assertRedirects(response, reverse("patient_detail", kwargs={"pk": patient.pk}))
        self.assertEqual(patient.yosh, 35)
        self.assertTrue(patient.gipertoniya)
        self.assertFalse(patient.qand_kasalligi)
        self.assertFalse(patient.yurak_kasalligi)

    def test_create_patient_without_name_is_rejected(self):
        response = self.client.post(reverse("patient_create"), {"yosh": "35", "jins": "E", "telefon": "+998 90 123 45 67"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Patient.objects.count(), 0)

    def test_create_patient_with_invalid_age_is_rejected(self):
        response = self.client.post(
            reverse("patient_create"), {"ism": "X", "yosh": "yosh emas", "jins": "E", "telefon": "+998 90 123 45 67"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Patient.objects.count(), 0)

    def test_edit_patient(self):
        patient = make_patient()
        response = self.client.post(
            reverse("patient_edit", kwargs={"pk": patient.pk}),
            {"ism": "Dilnoza Karimova", "yosh": "42", "jins": "A", "telefon": patient.telefon},
        )
        self.assertRedirects(response, reverse("patient_detail", kwargs={"pk": patient.pk}))
        patient.refresh_from_db()
        self.assertEqual(patient.ism, "Dilnoza Karimova")
        self.assertEqual(patient.yosh, 42)

    def test_delete_patient(self):
        patient = make_patient()
        response = self.client.post(reverse("patient_delete", kwargs={"pk": patient.pk}))
        self.assertRedirects(response, reverse("patient_list"))
        self.assertFalse(Patient.objects.filter(pk=patient.pk).exists())
