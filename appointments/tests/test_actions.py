from django.urls import reverse

from core.testing import ClinicTestCase


class AppointmentActionTests(ClinicTestCase):
    def setUp(self):
        self.login(self.receptionist)
        self.patient = self.make_patient()
        self.appointment = self.make_appointment(self.patient)

    def test_complete(self):
        response = self.client.post(reverse("appointment_complete", kwargs={"pk": self.appointment.pk}))
        self.assertRedirects(response, reverse("appointment_list"))
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.holat, "yakunlangan")

    def test_cancel(self):
        response = self.client.post(reverse("appointment_cancel", kwargs={"pk": self.appointment.pk}))
        self.assertRedirects(response, reverse("appointment_list"))
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.holat, "bekor_qilingan")

    def test_noshow(self):
        self.client.post(reverse("appointment_noshow", kwargs={"pk": self.appointment.pk}))
        self.appointment.refresh_from_db()
        self.patient.refresh_from_db()
        self.assertEqual(self.appointment.holat, "kelmagan")
        self.assertEqual(self.patient.kelmaganlar_soni, 1)

    def test_noshow_sent_twice_counts_the_patient_once(self):
        url = reverse("appointment_noshow", kwargs={"pk": self.appointment.pk})
        self.client.post(url)
        self.client.post(url)
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.kelmaganlar_soni, 1)

    def test_action_returns_to_the_page_it_came_from(self):
        response = self.client.post(
            reverse("appointment_complete", kwargs={"pk": self.appointment.pk}), {"next": reverse("dashboard")}
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_action_ignores_a_return_address_outside_the_site(self):
        response = self.client.post(
            reverse("appointment_complete", kwargs={"pk": self.appointment.pk}), {"next": "https://example.evil/"}
        )
        self.assertRedirects(response, reverse("appointment_list"))

    def test_status_actions_reject_get(self):
        for name in ("appointment_complete", "appointment_cancel", "appointment_noshow", "appointment_delete"):
            with self.subTest(action=name):
                response = self.client.get(reverse(name, kwargs={"pk": self.appointment.pk}))
                self.assertEqual(response.status_code, 405)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.holat, "rejalashtirilgan")

    def test_page_offers_status_actions_as_post_forms(self):
        response = self.client.get(reverse("appointment_list"))
        self.assertContains(
            response, '<form method="post" action="%s">' % reverse("appointment_complete", kwargs={"pk": self.appointment.pk})
        )
        self.assertNotContains(response, '%s?next=' % reverse("appointment_complete", kwargs={"pk": self.appointment.pk}))
