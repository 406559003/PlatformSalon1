# coupons/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Coupon
from .forms import CouponForm

@login_required
def coupon_list(request):
    store = request.user.store
    coupons = Coupon.objects.filter(store=store).order_by('-created_at')
    return render(request, 'coupons/coupon_list.html', {'coupons': coupons})

@login_required
def create_coupon(request):
    store = request.user.store
    if request.method == 'POST':
        form = CouponForm(request.POST)
        if form.is_valid():
            coupon = form.save(commit=False)
            coupon.store = store
            coupon.save()
            messages.success(request, 'สร้างคูปองเรียบร้อยแล้ว')
            return redirect('coupon_list')
    else:
        form = CouponForm()
    return render(request, 'coupons/coupon_form.html', {'form': form})

@login_required
def edit_coupon(request, pk):
    coupon = get_object_or_404(Coupon, pk=pk, store=request.user.store)
    if request.method == 'POST':
        form = CouponForm(request.POST, instance=coupon)
        if form.is_valid():
            form.save()
            messages.success(request, 'แก้ไขคูปองเรียบร้อยแล้ว')
            return redirect('coupon_list')
    else:
        form = CouponForm(instance=coupon)
    return render(request, 'coupons/coupon_form.html', {'form': form})