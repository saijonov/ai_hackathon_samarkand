from datetime import timedelta

from django.db.models import Count
from django.shortcuts import render
from .permissions import ADMIN_ROLES, ALL_ROLES, role_required
from django.utils import timezone

from appointments.models import Appointment
from patients.models import Patient

WEEKDAYS_SHORT = ['Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh', 'Ya']
WEEKDAYS = ['Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba', 'Juma', 'Shanba', 'Yakshanba']


@role_required(*ADMIN_ROLES)
def subscriptions(request):
    return render(request, 'subscriptions.html')


@role_required(*ALL_ROLES)
def dashboard(request):
    today = timezone.now().date()

    total_patients = Patient.objects.count()
    today_appointments = Appointment.objects.filter(uchrashuv_sanasi__date=today).count()
    high_risk_count = Appointment.objects.filter(
        uchrashuv_sanasi__date=today, kelmay_qolish_riski__gte=0.7
    ).count()
    completed_today = Appointment.objects.filter(
        uchrashuv_sanasi__date=today, holat='yakunlangan'
    ).count()

    todays_appointments = (
        Appointment.objects.filter(uchrashuv_sanasi__date=today)
        .select_related('bemor')
        .order_by('uchrashuv_sanasi')[:10]
    )

    high_risk_appointments = (
        Appointment.objects.filter(holat='rejalashtirilgan', kelmay_qolish_riski__gte=0.7)
        .select_related('bemor')
        .order_by('-kelmay_qolish_riski')[:5]
    )

    bolim_names = dict(Appointment.BOLIM_CHOICES)
    dept_counts = {}
    for row in Appointment.objects.filter(uchrashuv_sanasi__date=today).values('bolim').annotate(count=Count('id')):
        key = str(row['bolim']).lower()
        dept_counts[key] = dept_counts.get(key, 0) + row['count']
    dept_max = max(dept_counts.values(), default=0)
    dept_stats = [
        {
            'name': bolim_names.get(key, key.capitalize()),
            'count': count,
            'share': round(count * 100 / dept_max) if dept_max else 0,
        }
        for key, count in sorted(dept_counts.items(), key=lambda item: -item[1])
    ]

    scheduled_today = Appointment.objects.filter(uchrashuv_sanasi__date=today, holat='rejalashtirilgan')
    next_appointment = (
        scheduled_today.filter(uchrashuv_sanasi__gte=timezone.now()).select_related('bemor').order_by('uchrashuv_sanasi').first()
        or scheduled_today.select_related('bemor').order_by('uchrashuv_sanasi').first()
    )

    week = []
    for offset in range(-3, 4):
        day = today + timedelta(days=offset)
        week.append({
            'label': WEEKDAYS_SHORT[day.weekday()],
            'title': f"{WEEKDAYS[day.weekday()]}, {day.strftime('%d.%m')}",
            'count': Appointment.objects.filter(uchrashuv_sanasi__date=day).count(),
            'today': offset == 0,
        })

    context = {
        'total_patients': total_patients,
        'today_appointments': today_appointments,
        'high_risk_count': high_risk_count,
        'completed_today': completed_today,
        'scheduled_today_count': scheduled_today.count(),
        'next_appointment': next_appointment,
        'todays_appointments': todays_appointments,
        'high_risk_appointments': high_risk_appointments,
        'dept_stats': dept_stats,
        'week': week,
        'week_total': sum(d['count'] for d in week),
    }

    return render(request, 'dashboard.html', context)
