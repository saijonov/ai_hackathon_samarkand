import json

from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from core.permissions import ALL_ROLES, role_required
from django.views.decorators.csrf import csrf_exempt

from ml_models.predictor import get_risk_level_uzbek, predict_diabetes, predict_heart_disease
from protocols.gpt_service import extract_patient_data_from_transcript

from .models import Patient


@role_required(*ALL_ROLES)
def patient_list(request):
    query = request.GET.get('q', '')

    if query:
        patients = Patient.objects.filter(
            Q(ism__icontains=query) | Q(telefon__icontains=query)
        )
    else:
        patients = Patient.objects.all()

    context = {
        'patients': patients,
        'query': query,
    }

    return render(request, 'patients/patient_list.html', context)


@role_required(*ALL_ROLES)
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    diabetes_risk = predict_diabetes(patient) * 100
    heart_risk = predict_heart_disease(patient) * 100

    diabetes_risk_level = get_risk_level_uzbek(diabetes_risk / 100)
    heart_risk_level = get_risk_level_uzbek(heart_risk / 100)

    appointments = patient.uchrashuvlar.all()[:10]
    screenings = patient.tekshiruvlar.all()[:5]
    protocols = patient.protokollar.all()[:5]

    context = {
        'patient': patient,
        'diabetes_risk': diabetes_risk,
        'heart_risk': heart_risk,
        'diabetes_risk_level': diabetes_risk_level,
        'heart_risk_level': heart_risk_level,
        'appointments': appointments,
        'screenings': screenings,
        'protocols': protocols,
    }

    return render(request, 'patients/patient_detail.html', context)


@role_required(*ALL_ROLES)
def patient_create(request):
    if request.method == 'POST':
        try:
            ism = request.POST.get('ism', '').strip()
            yosh_str = request.POST.get('yosh', '').strip()
            jins = request.POST.get('jins', '').strip()
            telefon = request.POST.get('telefon', '').strip()

            if not ism:
                messages.error(request, "Ism kiritilishi shart!")
                return render(request, 'patients/patient_form.html')
            if not yosh_str:
                messages.error(request, "Yosh kiritilishi shart!")
                return render(request, 'patients/patient_form.html')
            if not jins:
                messages.error(request, "Jins tanlanishi shart!")
                return render(request, 'patients/patient_form.html')
            if not telefon:
                messages.error(request, "Telefon kiritilishi shart!")
                return render(request, 'patients/patient_form.html')

            patient = Patient.objects.create(
                ism=ism,
                yosh=int(yosh_str),
                jins=jins,
                telefon=telefon,
                manzil=request.POST.get('manzil', ''),
                qon_guruhi=request.POST.get('qon_guruhi', ''),
                allergiyalar=request.POST.get('allergiyalar', ''),
                qand_kasalligi=request.POST.get('qand_kasalligi') == 'on',
                gipertoniya=request.POST.get('gipertoniya') == 'on',
                yurak_kasalligi=request.POST.get('yurak_kasalligi') == 'on',
            )
            messages.success(request, f"Bemor {patient.ism} muvaffaqiyatli qo'shildi!")
            return redirect('patient_detail', pk=patient.pk)
        except ValueError as e:
            messages.error(request, "Yosh to'g'ri formatda kiritilishi kerak!")
        except Exception as e:
            messages.error(request, f"Xato: {str(e)}")

    return render(request, 'patients/patient_form.html')


@role_required(*ALL_ROLES)
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    if request.method == 'POST':
        try:
            patient.ism = request.POST.get('ism')
            patient.yosh = int(request.POST.get('yosh'))
            patient.jins = request.POST.get('jins')
            patient.telefon = request.POST.get('telefon')
            patient.manzil = request.POST.get('manzil', '')
            patient.qon_guruhi = request.POST.get('qon_guruhi', '')
            patient.allergiyalar = request.POST.get('allergiyalar', '')
            patient.qand_kasalligi = request.POST.get('qand_kasalligi') == 'on'
            patient.gipertoniya = request.POST.get('gipertoniya') == 'on'
            patient.yurak_kasalligi = request.POST.get('yurak_kasalligi') == 'on'
            patient.save()

            messages.success(request, "Bemor ma'lumotlari yangilandi!")
            return redirect('patient_detail', pk=patient.pk)
        except Exception as e:
            messages.error(request, f"Xato: {str(e)}")

    context = {'patient': patient, 'is_edit': True}
    return render(request, 'patients/patient_form.html', context)


@role_required(*ALL_ROLES)
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    if request.method == 'POST':
        patient.delete()
        messages.success(request, "Bemor o'chirildi!")
        return redirect('patient_list')

    return redirect('patient_detail', pk=pk)


@csrf_exempt
@role_required(*ALL_ROLES)
def extract_patient_from_transcript(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            transcript = data.get('transcript')

            if not transcript:
                return JsonResponse({
                    'success': False,
                    'error': 'transcript kerak'
                }, status=400)

            extracted_data = extract_patient_data_from_transcript(transcript)

            if 'error' in extracted_data:
                return JsonResponse({
                    'success': False,
                    'error': extracted_data['error']
                }, status=400)

            return JsonResponse({
                'success': True,
                'data': extracted_data,
                'message': "Ma'lumotlar muvaffaqiyatli ajratib olindi!"
            })

        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Noto\'g\'ri JSON format'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    return JsonResponse({
        'success': False,
        'error': 'POST so\'rov kerak'
    }, status=405)
