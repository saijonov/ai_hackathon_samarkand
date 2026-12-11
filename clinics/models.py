from django.db import models


class Clinic(models.Model):
    nomi = models.CharField(max_length=200, verbose_name='Nomi')
    telefon = models.CharField(max_length=20, blank=True, verbose_name='Telefon')
    manzil = models.CharField(max_length=300, blank=True, verbose_name='Manzil')
    ish_vahti = models.CharField(max_length=200, blank=True, verbose_name='Ish vaqti')
    yaratilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan sana')

    class Meta:
        verbose_name = 'Klinika'
        verbose_name_plural = 'Klinikalar'
        ordering = ['nomi']

    def __str__(self):
        return self.nomi
