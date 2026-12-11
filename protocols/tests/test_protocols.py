from django.urls import reverse

from core.test_cases import ClinicTestCase
from patients.tests.factories import make_patient

from protocols.models import Protocol
from protocols.tests.factories import make_protocol, make_screening


class ProtocolPageTests(ClinicTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.patient = make_patient()
        cls.protocol = make_protocol(cls.patient)
        cls.screening = make_screening(cls.patient)

    def setUp(self):
        self.login(self.doctor)

    def test_every_protocol_page_opens(self):
        pages = {
            "protocol_list": ({"pk": self.patient.pk}, "protocols/protocol_list.html"),
            "protocol_create": ({"pk": self.patient.pk}, "protocols/protocol_form.html"),
            "protocol_detail": ({"pk": self.protocol.pk}, "protocols/protocol_detail.html"),
            "health_screening_create": ({"pk": self.patient.pk}, "protocols/screening_form.html"),
        }
        for name, (kwargs, template) in pages.items():
            with self.subTest(page=name):
                response = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)

    def test_patient_card_shows_the_screening(self):
        response = self.client.get(reverse("patient_detail", kwargs={"pk": self.patient.pk}))
        self.assertContains(response, "120/80")
        self.assertContains(response, reverse("health_screening_create", kwargs={"pk": self.patient.pk}))

    def test_schema_endpoint_returns_protocol_fields(self):
        response = self.client.get(reverse("get_protocol_schema"), {"type": "diabetes"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("glucose", response.json()["schema"])

    def test_schema_endpoint_requires_a_type(self):
        response = self.client.get(reverse("get_protocol_schema"))
        self.assertEqual(response.status_code, 400)


class ProtocolFormTests(ClinicTestCase):
    def setUp(self):
        self.login(self.doctor)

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

    def test_create_heart_protocol(self):
        patient = make_patient(jins="E", yosh=58)
        response = self.client.post(
            reverse("protocol_create", kwargs={"pk": patient.pk}),
            {
                "protocol_type": "heart",
                "sex": "1",
                "resting_bp": "150",
                "cholesterol": "260",
                "max_heart_rate": "120",
                "chest_pain_type": "3",
                "exercise_angina": "on",
            },
        )
        protocol = Protocol.objects.get(bemor=patient)
        self.assertRedirects(response, reverse("protocol_detail", kwargs={"pk": protocol.pk}))
        self.assertEqual(protocol.resting_bp, 150)
        self.assertTrue(protocol.exercise_angina)
        self.assertFalse(protocol.fasting_blood_sugar)

    def test_create_screening(self):
        patient = make_patient()
        response = self.client.post(
            reverse("health_screening_create", kwargs={"pk": patient.pk}),
            {
                "qon_bosimi_yuqori": "130",
                "qon_bosimi_past": "85",
                "puls": "76",
                "harorat": "36.8",
                "glyukoza": "105",
                "holesterin": "210",
                "bmi": "27.5",
            },
        )
        self.assertRedirects(response, reverse("patient_detail", kwargs={"pk": patient.pk}))
        screening = patient.tekshiruvlar.get()
        self.assertEqual(screening.glyukoza, 105.0)
        self.assertEqual(screening.bmi, 27.5)
