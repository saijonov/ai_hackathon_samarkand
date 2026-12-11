from django.urls import path
from django.views.generic import RedirectView

from core import views

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='dashboard', permanent=False)),
    path('home/', views.dashboard, name='dashboard'),
    path('subscriptions/', views.subscriptions, name='subscriptions'),
]
