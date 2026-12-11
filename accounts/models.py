from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from clinics.models import Clinic
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    class Rol(models.TextChoices):
        ADMIN = 'admin', 'Administrator'
        SHIFOKOR = 'shifokor', 'Shifokor'
        RESEPSHEN = 'resepshen', 'Resepshen'

    username = models.CharField(max_length=50, unique=True, verbose_name='Login')
    ism = models.CharField(max_length=200, verbose_name='Ism, familiya')
    rol = models.CharField(max_length=20, choices=Rol.choices, verbose_name='Rol')
    klinika = models.ForeignKey(
        Clinic,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='xodimlar',
        verbose_name='Klinika',
    )
    bolim = models.CharField(max_length=50, blank=True, verbose_name="Bo'lim")
    telefon = models.CharField(max_length=20, blank=True, verbose_name='Telefon')
    is_active = models.BooleanField(default=True, verbose_name='Faol')
    is_staff = models.BooleanField(default=False, verbose_name='Admin paneliga kirish')
    qoshilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name='Qo\'shilgan sana')

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['ism']

    class Meta:
        verbose_name = 'Xodim'
        verbose_name_plural = 'Xodimlar'
        ordering = ['ism']

    def __str__(self):
        return self.ism
