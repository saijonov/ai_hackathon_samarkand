from django.db.models import Q
from django.shortcuts import get_object_or_404

from .models import Patient


def clinic_patients(clinic):
    return Patient.objects.filter(klinika=clinic)


def clinic_patient(clinic, pk):
    return get_object_or_404(clinic_patients(clinic), pk=pk)


def search_patients(clinic, query):
    return clinic_patients(clinic).filter(Q(ism__icontains=query) | Q(telefon__icontains=query))
