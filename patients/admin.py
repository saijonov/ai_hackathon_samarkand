from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['ism', 'yosh', 'jins', 'telefon', 'umumiy_uchrashuvlar', 'kelmaganlar_soni', 'yaratilgan_sana']
    list_filter = ['jins', 'qand_kasalligi', 'gipertoniya', 'yurak_kasalligi']
    search_fields = ['ism', 'telefon']
    date_hierarchy = 'yaratilgan_sana'
