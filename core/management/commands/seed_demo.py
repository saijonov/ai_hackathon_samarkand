from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from appointments.models import Appointment
from clinics.services import create_clinic
from ml_models import risk
from patients.models import Patient

CLINIC_NAME = "Shifo klinika"
CLINIC_PHONE = "+998 71 200 44 88"
ADMIN = ("aziza", "Aziza Yusupova")
PASSWORD = "demo1234"
STAFF = (
    ("botir", "Botir Tursunov", User.Rol.SHIFOKOR, "kardiologiya"),
    ("dilnoza", "Dilnoza Hasanova", User.Rol.SHIFOKOR, "endokrinologiya"),
    ("malika", "Malika Ibragimova", User.Rol.RESEPSHEN, ""),
)
DOCTORS = (("Dr. Aziza Yusupova", "terapiya"), ("Dr. Botir Tursunov", "kardiologiya"), ("Dr. Dilnoza Hasanova", "endokrinologiya"))
PATIENTS = (
    ("Sherzod Nazarov", 52, "E", "+998 90 123 45 67", "gipertoniya"),
    ("Dilnoza Usmonova", 41, "A", "+998 91 234 56 78", "qand_kasalligi"),
    ("Jasur Toshmatov", 35, "E", "+998 93 345 67 89", ""),
    ("Malika Karimova", 29, "A", "+998 94 456 78 90", ""),
    ("Bobur Aliyev", 47, "E", "+998 90 567 89 01", "yurak_kasalligi"),
    ("Nigora Raximova", 63, "A", "+998 91 678 90 12", "gipertoniya qand_kasalligi"),
    ("Sardor Mahmudov", 58, "E", "+998 93 789 01 23", ""),
    ("Zebo Yuldasheva", 24, "A", "+998 97 890 12 34", ""),
    ("Otabek Ismoilov", 44, "E", "+998 99 901 23 45", "qand_kasalligi"),
    ("Gulnara Sattorova", 67, "A", "+998 90 112 34 56", "gipertoniya yurak_kasalligi"),
    ("Ravshan Abdullaev", 71, "E", "+998 91 223 45 67", "gipertoniya"),
    ("Madina Tursunova", 33, "A", "+998 93 334 56 78", ""),
    ("Ilhom Hamidov", 38, "E", "+998 94 445 67 89", ""),
    ("Zulfiya Nazarova", 56, "A", "+998 97 556 78 90", "qand_kasalligi"),
)
SCHEDULE = (
    (0, -6, 9, 0, "yakunlangan"),
    (0, 0, 9, 0, "rejalashtirilgan"),
    (1, -12, 10, 30, "yakunlangan"),
    (1, -1, 10, 30, "yakunlangan"),
    (1, 3, 10, 30, "rejalashtirilgan"),
    (2, -3, 14, 0, "kelmagan"),
    (2, 0, 11, 0, "rejalashtirilgan"),
    (3, -8, 8, 30, "yakunlangan"),
    (3, 1, 8, 30, "rejalashtirilgan"),
    (4, -2, 16, 0, "bekor_qilingan"),
    (4, 0, 15, 0, "rejalashtirilgan"),
    (5, -20, 9, 30, "yakunlangan"),
    (5, -4, 9, 30, "yakunlangan"),
    (5, 2, 9, 30, "rejalashtirilgan"),
    (6, 0, 12, 0, "rejalashtirilgan"),
    (7, -5, 17, 0, "yakunlangan"),
    (7, 4, 17, 0, "rejalashtirilgan"),
    (8, -10, 11, 30, "kelmagan"),
    (8, -2, 11, 30, "yakunlangan"),
    (8, 5, 11, 30, "rejalashtirilgan"),
    (9, -15, 13, 0, "yakunlangan"),
    (9, 0, 16, 30, "rejalashtirilgan"),
    (10, -1, 10, 0, "bekor_qilingan"),
    (10, 1, 10, 0, "rejalashtirilgan"),
    (11, -7, 9, 30, "yakunlangan"),
    (11, 0, 8, 30, "rejalashtirilgan"),
    (12, -9, 15, 30, "yakunlangan"),
    (12, 6, 15, 30, "rejalashtirilgan"),
    (13, 0, 14, 0, "rejalashtirilgan"),
)


def local_time(day_offset, hour, minute):
    day = timezone.localdate() + timedelta(days=day_offset)
    return timezone.make_aware(datetime.combine(day, time(hour, minute)))


class Command(BaseCommand):
    help = "Namuna klinika, xodimlar, bemorlar va uchrashuvlarni yaratadi"

    def add_arguments(self, parser):
        parser.add_argument("--fresh", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        admin = User.objects.filter(username=ADMIN[0]).first()
        if admin and not options["fresh"]:
            raise CommandError("Namuna ma'lumotlar allaqachon mavjud. Qayta yaratish uchun --fresh bering.")
        if admin:
            admin.klinika.delete()

        clinic, _ = create_clinic(
            nomi=CLINIC_NAME, username=ADMIN[0], ism=ADMIN[1], password=PASSWORD, telefon=CLINIC_PHONE
        )
        for username, ism, rol, bolim in STAFF:
            User.objects.create_user(
                username=username, password=PASSWORD, ism=ism, rol=rol, klinika=clinic, bolim=bolim
            )

        patients = []
        for ism, yosh, jins, telefon, conditions in PATIENTS:
            fields = {name: True for name in conditions.split()}
            patients.append(Patient.objects.create(klinika=clinic, ism=ism, yosh=yosh, jins=jins, telefon=telefon, **fields))

        now = timezone.now()
        for index, (patient_index, day_offset, hour, minute, holat) in enumerate(SCHEDULE):
            patient = patients[patient_index]
            when = local_time(day_offset, hour, minute)
            doctor, bolim = DOCTORS[(patient_index + day_offset) % len(DOCTORS)]
            sms = holat == "rejalashtirilgan" and index % 2 == 0
            Appointment.objects.create(
                bemor=patient,
                uchrashuv_sanasi=when,
                shifokor=doctor,
                bolim=bolim,
                holat=holat,
                sms_yuborildi=sms,
                kelmay_qolish_riski=risk.predict_noshow(
                    {
                        "yosh": patient.yosh,
                        "jins": patient.jins,
                        "kunlar_farqi": max(0, (when - now).days),
                        "sms_yuborildi": sms,
                        "gipertoniya": patient.gipertoniya,
                        "qand_kasalligi": patient.qand_kasalligi,
                    }
                ),
            )

        self.stdout.write(
            f"{clinic.nomi}: {len(patients)} bemor, {len(SCHEDULE)} uchrashuv. Parol: {PASSWORD}"
        )
