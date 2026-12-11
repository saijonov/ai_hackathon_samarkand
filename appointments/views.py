from datetime import timedelta

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.http import redirect_back
from core.permissions import ALL_ROLES, role_required
from ml_models.predictor import predict_diabetes, predict_heart_disease, predict_noshow
from patients.selectors import clinic_patient, clinic_patients

from .models import Appointment
from .selectors import clinic_appointment, clinic_appointments


@role_required(*ALL_ROLES)
def appointment_list(request):
    appointments = clinic_appointments(request.user.klinika)
    counts = {
        'all': appointments.count(),
        'rejalashtirilgan': appointments.filter(holat='rejalashtirilgan').count(),
        'yakunlangan': appointments.filter(holat='yakunlangan').count(),
        'kelmagan': appointments.filter(holat='kelmagan').count(),
        'bekor_qilingan': appointments.filter(holat='bekor_qilingan').count(),
    }

    query = request.GET.get('q', '').strip()
    holat = request.GET.get('holat', '')
    risk = request.GET.get('risk', '')
    date_filter = request.GET.get('date', '')

    if query:
        appointments = appointments.filter(
            Q(bemor__ism__icontains=query) | Q(shifokor__icontains=query) | Q(bemor__telefon__icontains=query)
        )

    if holat:
        appointments = appointments.filter(holat=holat)

    if risk == 'past':
        appointments = appointments.filter(kelmay_qolish_riski__lt=0.3)
    elif risk == 'orta':
        appointments = appointments.filter(kelmay_qolish_riski__gte=0.3, kelmay_qolish_riski__lt=0.7)
    elif risk == 'yuqori':
        appointments = appointments.filter(kelmay_qolish_riski__gte=0.7)

    today = timezone.now().date()
    if date_filter == 'bugun':
        appointments = appointments.filter(uchrashuv_sanasi__date=today)
    elif date_filter == 'ertaga':
        appointments = appointments.filter(uchrashuv_sanasi__date=today + timedelta(days=1))
    elif date_filter == 'hafta':
        appointments = appointments.filter(uchrashuv_sanasi__date__range=[today, today + timedelta(days=7)])

    context = {
        'appointments': appointments[:50],
        'counts': counts,
        'query': query,
        'holat': holat,
        'risk': risk,
        'date_filter': date_filter,
    }
    return render(request, 'appointments/appointment_list.html', context)


@role_required(*ALL_ROLES)
def appointment_create(request):
    clinic = request.user.klinika
    patients = clinic_patients(clinic).order_by('ism')

    if request.method == 'POST':
        patient = clinic_patient(clinic, request.POST.get('bemor') or 0)
        try:
            appointment = Appointment(
                bemor=patient,
                uchrashuv_sanasi=request.POST.get('uchrashuv_sanasi'),
                shifokor=request.POST.get('shifokor'),
                bolim=request.POST.get('bolim'),
                sms_yuborildi=request.POST.get('sms_yuborildi') == 'on',
                izoh=request.POST.get('izoh', ''),
            )
            appointment.save()

            appointment.kelmay_qolish_riski = predict_noshow(patient, appointment)
            appointment.qand_riski = predict_diabetes(patient)
            appointment.yurak_riski = predict_heart_disease(patient)
            appointment.save()

            patient.umumiy_uchrashuvlar += 1
            patient.save()

            if appointment.kelmay_qolish_riski >= 0.7:
                messages.warning(
                    request,
                    f"Diqqat! Kelmay qolish riski yuqori: {appointment.kelmay_qolish_riski*100:.1f}%"
                )
            else:
                messages.success(request, "Uchrashuv muvaffaqiyatli yaratildi!")

            return redirect('appointment_list')
        except Exception as e:
            messages.error(request, f"Xato: {str(e)}")

    return render(request, 'appointments/appointment_form.html', {'patients': patients, 'bolimlar': Appointment.BOLIM_CHOICES})


@role_required(*ALL_ROLES)
def appointment_edit(request, pk):
    appointment = clinic_appointment(request.user.klinika, pk)

    if request.method == 'POST':
        try:
            appointment.uchrashuv_sanasi = request.POST.get('uchrashuv_sanasi')
            appointment.shifokor = request.POST.get('shifokor')
            appointment.bolim = request.POST.get('bolim')
            appointment.sms_yuborildi = request.POST.get('sms_yuborildi') == 'on'
            appointment.izoh = request.POST.get('izoh', '')
            appointment.save()

            messages.success(request, "Uchrashuv yangilandi!")
            return redirect('appointment_list')
        except Exception as e:
            messages.error(request, f"Xato: {str(e)}")

    patients = clinic_patients(request.user.klinika).order_by('ism')
    context = {'appointment': appointment, 'patients': patients, 'is_edit': True, 'bolimlar': Appointment.BOLIM_CHOICES}
    return render(request, 'appointments/appointment_form.html', context)


@require_POST
@role_required(*ALL_ROLES)
def appointment_delete(request, pk):
    appointment = clinic_appointment(request.user.klinika, pk)
    appointment.delete()
    messages.success(request, "Uchrashuv o'chirildi!")
    return redirect_back(request, 'appointment_list')


@require_POST
@role_required(*ALL_ROLES)
def appointment_complete(request, pk):
    appointment = clinic_appointment(request.user.klinika, pk)
    appointment.holat = 'yakunlangan'
    appointment.save()
    messages.success(request, "Uchrashuv yakunlandi!")
    return redirect_back(request, 'appointment_list')


@require_POST
@role_required(*ALL_ROLES)
def appointment_cancel(request, pk):
    appointment = clinic_appointment(request.user.klinika, pk)
    appointment.holat = 'bekor_qilingan'
    appointment.save()
    messages.warning(request, "Uchrashuv bekor qilindi!")
    return redirect_back(request, 'appointment_list')


@require_POST
@role_required(*ALL_ROLES)
def appointment_noshow(request, pk):
    appointment = clinic_appointment(request.user.klinika, pk)
    if appointment.holat != 'kelmagan':
        appointment.holat = 'kelmagan'
        appointment.save()

        patient = appointment.bemor
        patient.kelmaganlar_soni += 1
        patient.save()

    messages.info(request, "Uchrashuv 'kelmagan' deb belgilandi!")
    return redirect_back(request, 'appointment_list')
