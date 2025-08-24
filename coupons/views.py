# coupons/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Coupon
from .forms import CouponForm

@login_required
def coupon_list(request):
    store = request.user.store
    coupons = Coupon.objects.filter(store=store).order_by('-created_at')
    return render(request, 'coupons/coupon_list.html', {'coupons': coupons})

@login_required
def create_coupon(request):
    if request.method == 'POST':
        form = CouponForm(request.POST)
        if form.is_valid():
            coupon = form.save(commit=False)
            coupon.store = request.user.store
            coupon.save()
            return redirect('coupon_list')
    else:
        form = CouponForm()
    return render(request, 'coupons/coupon_form.html', {'form': form})