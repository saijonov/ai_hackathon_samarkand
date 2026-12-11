from django.core.management.base import BaseCommand, CommandError
from django.utils.crypto import get_random_string

from accounts.models import User
from clinics.services import create_clinic

PASSWORD_SYMBOLS = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


class Command(BaseCommand):
    help = "Yangi klinika va uning administratorini yaratadi"

    def add_arguments(self, parser):
        parser.add_argument("nomi")
        parser.add_argument("username")
        parser.add_argument("ism")
        parser.add_argument("--telefon", default="")
        parser.add_argument("--password")

    def handle(self, *args, **options):
        if User.objects.filter(username=options["username"]).exists():
            raise CommandError(f"Login {options['username']} band. Boshqa login tanlang.")
        password = options["password"] or get_random_string(12, allowed_chars=PASSWORD_SYMBOLS)
        clinic, admin = create_clinic(
            nomi=options["nomi"],
            username=options["username"],
            ism=options["ism"],
            password=password,
            telefon=options["telefon"],
        )
        self.stdout.write(f"{clinic.nomi} yaratildi.")
        self.stdout.write(f"Login: {admin.username}")
        self.stdout.write(f"Parol: {password}")
