from django.db import transaction

from accounts.models import User

from .models import Clinic


@transaction.atomic
def create_clinic(nomi, username, ism, password, telefon=""):
    clinic = Clinic.objects.create(nomi=nomi, telefon=telefon)
    admin = User.objects.create_user(
        username=username, password=password, ism=ism, rol=User.Rol.ADMIN, klinika=clinic
    )
    return clinic, admin
