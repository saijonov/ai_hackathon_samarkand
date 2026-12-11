from django.db import models


class Patient(models.Model):
    JINS_CHOICES = [
        ('E', 'Erkak'),
        ('A', 'Ayol'),
    ]

    QON_GURUHI_CHOICES = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
    ]

    klinika = models.ForeignKey(
        'clinics.Clinic',
        on_delete=models.CASCADE,
        related_name='bemorlar',
        verbose_name='Klinika',
    )
    ism = models.CharField(max_length=200, verbose_name='Ism')
    yosh = models.IntegerField(verbose_name='Yosh')
    jins = models.CharField(max_length=1, choices=JINS_CHOICES, verbose_name='Jins')
    telefon = models.CharField(max_length=20, verbose_name='Telefon')
    manzil = models.TextField(blank=True, null=True, verbose_name='Manzil')
    qon_guruhi = models.CharField(
        max_length=3,
        choices=QON_GURUHI_CHOICES,
        blank=True,
        null=True,
        verbose_name='Qon guruhi'
    )
    allergiyalar = models.TextField(blank=True, null=True, verbose_name='Allergiyalar')
    qand_kasalligi = models.BooleanField(default=False, verbose_name='Qand kasalligi')
    gipertoniya = models.BooleanField(default=False, verbose_name='Gipertoniya')
    yurak_kasalligi = models.BooleanField(default=False, verbose_name='Yurak kasalligi')
    umumiy_uchrashuvlar = models.IntegerField(default=0, verbose_name='Umumiy uchrashuvlar')
    kelmaganlar_soni = models.IntegerField(default=0, verbose_name='Kelmaganlar soni')
    yaratilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan sana')

    class Meta:
        verbose_name = 'Bemor'
        verbose_name_plural = 'Bemorlar'
        ordering = ['-yaratilgan_sana']

    def kelmay_qolish_darajasi(self):
        if self.umumiy_uchrashuvlar == 0:
            return 0
        return round((self.kelmaganlar_soni / self.umumiy_uchrashuvlar) * 100, 1)

    def __str__(self):
        return f"{self.ism} - {self.yosh} yosh"
