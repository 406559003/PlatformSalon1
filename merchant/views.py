# merchant/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import StoreSignUpForm
from .models import Store

def signup(request):
    """
    Handles user registration for new stores.
    """
    if request.method == 'POST':
        form = StoreSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # login() will automatically set a session and authenticate the user.
            login(request, user)
            # Add a success message to display after login.
            messages.success(request, 'การสมัครสมาชิกสำเร็จแล้ว! โปรดรอการอนุมัติจากผู้ดูแลระบบ')
            return redirect('dashboard')
    else:
        form = StoreSignUpForm()
    return render(request, 'merchant/signup.html', {'form': form})

@login_required
def dashboard(request):
    """
    Displays the dashboard based on the store's approval status.
    """
    try:
        store = request.user.store
        
        if store.is_approved:
            return render(request, 'merchant/dashboard.html', {'store': store})
        else:
            return render(request, 'merchant/pending_approval.html', {'store': store})
            
    except Store.DoesNotExist:
        # If a Store object is not found for the user, redirect them to the login page.
        # This prevents errors if the user's data is incomplete.
        return redirect('login')