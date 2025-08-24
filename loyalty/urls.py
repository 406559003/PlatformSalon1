# loyalty/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('settings/', views.loyalty_settings, name='loyalty_settings'),
]