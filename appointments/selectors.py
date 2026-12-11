from django.shortcuts import get_object_or_404

from .models import Appointment


def clinic_appointments(clinic):
    return Appointment.objects.filter(bemor__klinika=clinic).select_related('bemor')


def clinic_appointment(clinic, pk):
    return get_object_or_404(Appointment.objects.filter(bemor__klinika=clinic), pk=pk)
