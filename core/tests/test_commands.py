from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from appointments.models import Appointment
from clinics.models import Clinic
from core.management.commands import seed_demo


def run(**options):
    call_command("seed_demo", stdout=StringIO(), **options)


class SeedDemoTests(TestCase):
    def test_creates_one_clinic_with_staff_patients_and_appointments(self):
        run()

        clinic = Clinic.objects.get()
        self.assertEqual(clinic.xodimlar.count(), 4)
        self.assertEqual(clinic.bemorlar.count(), len(seed_demo.PATIENTS))
        self.assertEqual(Appointment.objects.count(), len(seed_demo.SCHEDULE))
        for staff in clinic.xodimlar.all():
            self.assertTrue(staff.check_password(seed_demo.PASSWORD), staff.username)

    def test_past_visits_have_a_final_status_and_some_are_booked_today(self):
        run()

        self.assertEqual(set(Appointment.objects.values_list("holat", flat=True)), set(dict(Appointment.HOLAT_CHOICES)))
        self.assertGreaterEqual(Appointment.objects.filter(uchrashuv_sanasi__date=timezone.localdate()).count(), 5)
        for appointment in Appointment.objects.filter(
            uchrashuv_sanasi__date__lt=timezone.localdate(), holat="rejalashtirilgan"
        ):
            self.fail("earlier appointment left as planned: %s" % appointment)

    def test_second_run_is_refused_until_fresh_is_given(self):
        run()

        with self.assertRaises(CommandError):
            run()
        self.assertEqual(Clinic.objects.count(), 1)

        run(fresh=True)
        self.assertEqual(Clinic.objects.count(), 1)
        self.assertEqual(Appointment.objects.count(), len(seed_demo.SCHEDULE))
