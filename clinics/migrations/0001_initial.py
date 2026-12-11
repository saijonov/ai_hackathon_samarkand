from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Clinic',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nomi', models.CharField(max_length=200, verbose_name='Nomi')),
                ('telefon', models.CharField(blank=True, max_length=20, verbose_name='Telefon')),
                ('manzil', models.CharField(blank=True, max_length=300, verbose_name='Manzil')),
                ('ish_vahti', models.CharField(blank=True, max_length=200, verbose_name='Ish vaqti')),
                ('yaratilgan_sana', models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan sana')),
            ],
            options={
                'verbose_name': 'Klinika',
                'verbose_name_plural': 'Klinikalar',
                'ordering': ['nomi'],
            },
        ),
    ]
