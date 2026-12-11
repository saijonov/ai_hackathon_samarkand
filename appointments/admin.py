from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['bemor', 'uchrashuv_sanasi', 'shifokor', 'bolim', 'holat', 'kelmay_qolish_riski']
    list_filter = ['holat', 'bolim', 'sms_yuborildi']
    search_fields = ['bemor__ism', 'shifokor']
    date_hierarchy = 'uchrashuv_sanasi'
    raw_id_fields = ['bemor']
