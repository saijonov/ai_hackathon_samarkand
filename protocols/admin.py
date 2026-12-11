from django.contrib import admin

from .models import HealthScreening, Protocol


@admin.register(HealthScreening)
class HealthScreeningAdmin(admin.ModelAdmin):
    list_display = ['bemor', 'tekshirilgan_sana', 'qand_ehtimoli', 'yurak_ehtimoli']
    list_filter = ['tekshirilgan_sana']
    search_fields = ['bemor__ism']
    date_hierarchy = 'tekshirilgan_sana'
    raw_id_fields = ['bemor', 'uchrashuv']


@admin.register(Protocol)
class ProtocolAdmin(admin.ModelAdmin):
    list_display = ['bemor', 'protocol_type', 'yaratilgan_sana', 'shifokor', 'ai_prediction', 'risk_level']
    list_filter = ['protocol_type', 'risk_level']
    search_fields = ['bemor__ism', 'shifokor']
    date_hierarchy = 'yaratilgan_sana'
    raw_id_fields = ['bemor']
