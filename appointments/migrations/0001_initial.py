import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('patients', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Appointment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('uchrashuv_sanasi', models.DateTimeField(verbose_name='Uchrashuv sanasi')),
                ('rejalashtirilgan_sana', models.DateTimeField(auto_now_add=True, verbose_name='Rejalashtirilgan sana')),
                ('shifokor', models.CharField(max_length=200, verbose_name='Shifokor')),
                ('bolim', models.CharField(choices=[('terapiya', 'Terapiya'), ('kardiologiya', 'Kardiologiya'), ('endokrinologiya', 'Endokrinologiya'), ('nevrologiya', 'Nevrologiya'), ('pediatriya', 'Pediatriya'), ('ginekologiya', 'Ginekologiya'), ('boshqa', 'Boshqa')], max_length=50, verbose_name="Bo'lim")),
                ('sms_yuborildi', models.BooleanField(default=False, verbose_name='SMS yuborildi')),
                ('kelmay_qolish_riski', models.FloatField(blank=True, null=True, verbose_name='Kelmay qolish riski')),
                ('qand_riski', models.FloatField(blank=True, null=True, verbose_name='Qand riski')),
                ('yurak_riski', models.FloatField(blank=True, null=True, verbose_name='Yurak riski')),
                ('holat', models.CharField(choices=[('rejalashtirilgan', 'Rejalashtirilgan'), ('yakunlangan', 'Yakunlangan'), ('bekor_qilingan', 'Bekor qilingan'), ('kelmagan', 'Kelmagan')], default='rejalashtirilgan', max_length=50, verbose_name='Holat')),
                ('izoh', models.TextField(blank=True, verbose_name='Izoh')),
                ('bemor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='uchrashuvlar', to='patients.patient', verbose_name='Bemor')),
            ],
            options={
                'verbose_name': 'Uchrashuv',
                'verbose_name_plural': 'Uchrashuvlar',
                'ordering': ['-uchrashuv_sanasi'],
            },
        ),
    ]
