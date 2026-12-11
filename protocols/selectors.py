from django.shortcuts import get_object_or_404

from .models import Protocol


def clinic_protocols(clinic):
    return Protocol.objects.filter(bemor__klinika=clinic).select_related('bemor')


def clinic_protocol(clinic, pk):
    return get_object_or_404(Protocol.objects.filter(bemor__klinika=clinic), pk=pk)
