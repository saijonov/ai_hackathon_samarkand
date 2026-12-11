from django.test import TestCase
from django.urls import reverse

from patients.models import Patient, Protocol
from patients.tests.factories import make_patient


class PatientFormTests(TestCase):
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


class ProtocolFormTests(TestCase):
    def test_create_diabetes_protocol(self):
        patient = make_patient()
        response = self.client.post(
            reverse("protocol_create", kwargs={"pk": patient.pk}),
            {
                "protocol_type": "diabetes",
                "shifokor": "Dr. Botir Tursunov",
                "glucose": "145.5",
                "bmi": "31.2",
                "blood_pressure": "85",
                "insulin": "120",
                "skin_thickness": "30",
                "pregnancies": "2",
                "diabetes_pedigree": "0.85",
            },
        )
        protocol = Protocol.objects.get(bemor=patient)
        self.assertRedirects(response, reverse("protocol_detail", kwargs={"pk": protocol.pk}))
        self.assertEqual(protocol.glucose, 145.5)
        self.assertIsNotNone(protocol.ai_prediction)

    def test_protocol_requires_a_type(self):
        patient = make_patient()
        response = self.client.post(reverse("protocol_create", kwargs={"pk": patient.pk}), {"protocol_type": ""})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Protocol.objects.count(), 0)
