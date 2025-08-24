# myhome/views.py
from django.shortcuts import render

def landing_page(request):
    return render(request, 'myhome/landing_page.html')