from io import BytesIO
import json

from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from core.permissions import MEDICAL_ROLES, role_required
from django.views.decorators.csrf import csrf_exempt
from elevenlabs.client import ElevenLabs

from ml_models.predictor import (
    get_risk_level_uzbek,
    predict_diabetes,
    predict_diabetes_from_protocol,
    predict_heart_disease,
    predict_heart_disease_from_protocol,
)
from patients.models import Patient

from .gpt_service import extract_medical_data_from_transcript, get_schema_for_protocol
from .models import HealthScreening, Protocol


@role_required(*MEDICAL_ROLES)
def protocol_list(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    context = {
        'patient': patient,
        'protocols': patient.protokollar.all(),
    }
    return render(request, 'protocols/protocol_list.html', context)


@role_required(*MEDICAL_ROLES)
def protocol_create(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    if request.method == 'POST':
        try:
            protocol_type = request.POST.get('protocol_type')
            if not protocol_type:
                messages.error(request, "Protokol turi tanlanishi shart!")
                return render(request, 'protocols/protocol_form.html', {'patient': patient})

            protocol = Protocol(
                bemor=patient,
                protocol_type=protocol_type,
                shifokor=request.POST.get('shifokor', ''),
                izoh=request.POST.get('izoh', ''),
                transcript=request.POST.get('transcript', ''),
            )

            protocol.qon_guruhi = request.POST.get('qon_guruhi') or None
            protocol.allergiyalar = request.POST.get('allergiyalar', '')
            protocol.qand_kasalligi = request.POST.get('qand_kasalligi') == 'on'
            protocol.gipertoniya = request.POST.get('gipertoniya') == 'on'
            protocol.yurak_kasalligi = request.POST.get('yurak_kasalligi') == 'on'

            if protocol_type == 'diabetes':
                protocol.pregnancies = int(request.POST.get('pregnancies')) if request.POST.get('pregnancies') else None
                protocol.glucose = float(request.POST.get('glucose')) if request.POST.get('glucose') else None
                protocol.blood_pressure = int(request.POST.get('blood_pressure')) if request.POST.get('blood_pressure') else None
                protocol.skin_thickness = int(request.POST.get('skin_thickness')) if request.POST.get('skin_thickness') else None
                protocol.insulin = float(request.POST.get('insulin')) if request.POST.get('insulin') else None
                protocol.bmi = float(request.POST.get('bmi')) if request.POST.get('bmi') else None
                protocol.diabetes_pedigree = float(request.POST.get('diabetes_pedigree')) if request.POST.get('diabetes_pedigree') else None

            elif protocol_type == 'heart':
                protocol.sex = int(request.POST.get('sex')) if request.POST.get('sex') else None
                protocol.chest_pain_type = int(request.POST.get('chest_pain_type')) if request.POST.get('chest_pain_type') else None
                protocol.resting_bp = int(request.POST.get('resting_bp')) if request.POST.get('resting_bp') else None
                protocol.cholesterol = float(request.POST.get('cholesterol')) if request.POST.get('cholesterol') else None
                protocol.fasting_blood_sugar = request.POST.get('fasting_blood_sugar') == 'on'
                protocol.rest_ecg = int(request.POST.get('rest_ecg')) if request.POST.get('rest_ecg') else None
                protocol.max_heart_rate = int(request.POST.get('max_heart_rate')) if request.POST.get('max_heart_rate') else None
                protocol.exercise_angina = request.POST.get('exercise_angina') == 'on'
                protocol.oldpeak = float(request.POST.get('oldpeak')) if request.POST.get('oldpeak') else None
                protocol.slope = int(request.POST.get('slope')) if request.POST.get('slope') else None
                protocol.num_vessels = int(request.POST.get('num_vessels')) if request.POST.get('num_vessels') else None
                protocol.thal = int(request.POST.get('thal')) if request.POST.get('thal') else None

            protocol.save()

            if protocol_type == 'diabetes':
                risk = predict_diabetes_from_protocol(protocol)
            else:
                risk = predict_heart_disease_from_protocol(protocol)

            protocol.ai_prediction = round(risk * 100, 2)
            risk_info = get_risk_level_uzbek(risk)
            protocol.risk_level = risk_info['label']
            protocol.save()

            if protocol.qand_kasalligi and not patient.qand_kasalligi:
                patient.qand_kasalligi = True
            if protocol.gipertoniya and not patient.gipertoniya:
                patient.gipertoniya = True
            if protocol.yurak_kasalligi and not patient.yurak_kasalligi:
                patient.yurak_kasalligi = True
            patient.save()

            messages.success(request, f"Protokol muvaffaqiyatli yaratildi! AI bashorat: {protocol.ai_prediction}% ({protocol.risk_level})")
            return redirect('protocol_detail', pk=protocol.pk)

        except ValueError as e:
            messages.error(request, f"Ma'lumot formati noto'g'ri: {str(e)}")
        except Exception as e:
            messages.error(request, f"Xato: {str(e)}")

    context = {
        'patient': patient,
    }
    return render(request, 'protocols/protocol_form.html', context)


@role_required(*MEDICAL_ROLES)
def protocol_detail(request, pk):
    protocol = get_object_or_404(Protocol, pk=pk)

    context = {
        'protocol': protocol,
        'patient': protocol.bemor,
    }
    return render(request, 'protocols/protocol_detail.html', context)


@role_required(*MEDICAL_ROLES)
def health_screening_create(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    if request.method == 'POST':
        try:
            qon_bosimi_yuqori = request.POST.get('qon_bosimi_yuqori')
            qon_bosimi_past = request.POST.get('qon_bosimi_past')
            glyukoza = request.POST.get('glyukoza')
            bmi = request.POST.get('bmi')

            screening = HealthScreening(
                bemor=patient,
                qon_bosimi_yuqori=int(qon_bosimi_yuqori) if qon_bosimi_yuqori else None,
                qon_bosimi_past=int(qon_bosimi_past) if qon_bosimi_past else None,
                puls=int(request.POST.get('puls')) if request.POST.get('puls') else None,
                harorat=float(request.POST.get('harorat')) if request.POST.get('harorat') else None,
                glyukoza=float(glyukoza) if glyukoza else None,
                holesterin=float(request.POST.get('holesterin')) if request.POST.get('holesterin') else None,
                bmi=float(bmi) if bmi else None,
                izoh=request.POST.get('izoh', ''),
            )

            diabetes_risk = predict_diabetes(
                patient,
                glucose=float(glyukoza) if glyukoza else None,
                bmi=float(bmi) if bmi else None,
                blood_pressure=int(qon_bosimi_past) if qon_bosimi_past else None
            )

            heart_risk = predict_heart_disease(
                patient,
                blood_pressure=int(qon_bosimi_yuqori) if qon_bosimi_yuqori else None,
                cholesterol=float(request.POST.get('holesterin')) if request.POST.get('holesterin') else None
            )

            screening.qand_ehtimoli = diabetes_risk
            screening.yurak_ehtimoli = heart_risk
            screening.save()

            messages.success(request, "Tekshiruv muvaffaqiyatli saqlandi!")
            return redirect('patient_detail', pk=patient.pk)
        except Exception as e:
            messages.error(request, f"Xato: {str(e)}")

    context = {'patient': patient}
    return render(request, 'protocols/screening_form.html', context)


@csrf_exempt
@role_required(*MEDICAL_ROLES)
def transcribe_audio(request):
    if request.method == 'POST' and request.FILES.get('audio'):
        try:
            audio_file = request.FILES['audio']
            audio_data = BytesIO(audio_file.read())

            elevenlabs = ElevenLabs(api_key=settings.ELEVENLABS_API_KEY)

            transcription = elevenlabs.speech_to_text.convert(
                file=audio_data,
                model_id="scribe_v2",
                tag_audio_events=True,
                language_code="uzb",
                diarize=True,
            )

            return JsonResponse({
                'success': True,
                'transcription': str(transcription.text if hasattr(transcription, 'text') else transcription),
                'message': 'Audio muvaffaqiyatli transkripsiya qilindi!'
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e),
                'message': f'Xato: {str(e)}'
            }, status=400)

    return JsonResponse({
        'success': False,
        'message': 'Audio fayl topilmadi'
    }, status=400)


@csrf_exempt
@role_required(*MEDICAL_ROLES)
def extract_from_transcript(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            protocol_type = data.get('protocol_type')
            transcript = data.get('transcript')

            if not protocol_type or not transcript:
                return JsonResponse({
                    'success': False,
                    'error': 'protocol_type va transcript kerak'
                }, status=400)

            extracted_data = extract_medical_data_from_transcript(protocol_type, transcript)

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


@role_required(*MEDICAL_ROLES)
def get_protocol_schema(request):
    protocol_type = request.GET.get('type')
    if not protocol_type:
        return JsonResponse({'error': 'type parametri kerak'}, status=400)

    schema = get_schema_for_protocol(protocol_type)
    return JsonResponse({'schema': schema})
