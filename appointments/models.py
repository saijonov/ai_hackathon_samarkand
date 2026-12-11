from django.db import models

from patients.models import Patient


class Appointment(models.Model):
    BOLIM_CHOICES = [
        ('terapiya', 'Terapiya'),
        ('kardiologiya', 'Kardiologiya'),
        ('endokrinologiya', 'Endokrinologiya'),
        ('nevrologiya', 'Nevrologiya'),
        ('pediatriya', 'Pediatriya'),
        ('ginekologiya', 'Ginekologiya'),
        ('boshqa', 'Boshqa'),
    ]

    HOLAT_CHOICES = [
        ('rejalashtirilgan', 'Rejalashtirilgan'),
        ('yakunlangan', 'Yakunlangan'),
        ('bekor_qilingan', 'Bekor qilingan'),
        ('kelmagan', 'Kelmagan'),
    ]

    bemor = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='uchrashuvlar',
        verbose_name='Bemor'
    )
    uchrashuv_sanasi = models.DateTimeField(verbose_name='Uchrashuv sanasi')
    rejalashtirilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name='Rejalashtirilgan sana')
    shifokor = models.CharField(max_length=200, verbose_name='Shifokor')
    bolim = models.CharField(max_length=50, choices=BOLIM_CHOICES, verbose_name="Bo'lim")
    sms_yuborildi = models.BooleanField(default=False, verbose_name='SMS yuborildi')
    kelmay_qolish_riski = models.FloatField(null=True, blank=True, verbose_name='Kelmay qolish riski')
    qand_riski = models.FloatField(null=True, blank=True, verbose_name='Qand riski')
    yurak_riski = models.FloatField(null=True, blank=True, verbose_name='Yurak riski')
    holat = models.CharField(
        max_length=50,
        choices=HOLAT_CHOICES,
        default='rejalashtirilgan',
        verbose_name='Holat'
    )
    izoh = models.TextField(blank=True, verbose_name='Izoh')

    class Meta:
        verbose_name = 'Uchrashuv'
        verbose_name_plural = 'Uchrashuvlar'
        ordering = ['-uchrashuv_sanasi']

    def kunlar_farqi(self):
        if self.uchrashuv_sanasi and self.rejalashtirilgan_sana:
            delta = self.uchrashuv_sanasi - self.rejalashtirilgan_sana
            return delta.days
        return 0

    def __str__(self):
        return f"{self.bemor.ism} - {self.uchrashuv_sanasi.strftime('%d.%m.%Y %H:%M')}"
