import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('clinics', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Patient',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ism', models.CharField(max_length=200, verbose_name='Ism')),
                ('yosh', models.IntegerField(verbose_name='Yosh')),
                ('jins', models.CharField(choices=[('E', 'Erkak'), ('A', 'Ayol')], max_length=1, verbose_name='Jins')),
                ('telefon', models.CharField(max_length=20, verbose_name='Telefon')),
                ('manzil', models.TextField(blank=True, null=True, verbose_name='Manzil')),
                ('qon_guruhi', models.CharField(blank=True, choices=[('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), ('O+', 'O+'), ('O-', 'O-'), ('AB+', 'AB+'), ('AB-', 'AB-')], max_length=3, null=True, verbose_name='Qon guruhi')),
                ('allergiyalar', models.TextField(blank=True, null=True, verbose_name='Allergiyalar')),
                ('qand_kasalligi', models.BooleanField(default=False, verbose_name='Qand kasalligi')),
                ('gipertoniya', models.BooleanField(default=False, verbose_name='Gipertoniya')),
                ('yurak_kasalligi', models.BooleanField(default=False, verbose_name='Yurak kasalligi')),
                ('umumiy_uchrashuvlar', models.IntegerField(default=0, verbose_name='Umumiy uchrashuvlar')),
                ('kelmaganlar_soni', models.IntegerField(default=0, verbose_name='Kelmaganlar soni')),
                ('yaratilgan_sana', models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan sana')),
                ('klinika', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bemorlar', to='clinics.clinic', verbose_name='Klinika')),
            ],
            options={
                'verbose_name': 'Bemor',
                'verbose_name_plural': 'Bemorlar',
                'ordering': ['-yaratilgan_sana'],
            },
        ),
    ]
