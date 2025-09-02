# loyalty/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from customers.models import Customer
from sales.models import Receipt
from .models import LoyaltySetting
from .forms import LoyaltySettingForm
from django.contrib import messages
from decimal import Decimal # ต้อง import Decimal เข้ามาด้วย

def calculate_and_update_points(receipt):
    """
    Calculates and updates loyalty points for a customer based on a new receipt.
    """
    if receipt.customer:
        try:
            settings = LoyaltySetting.objects.get(store=receipt.store)
            points_per_baht = settings.points_per_baht
            # ดึงค่าเกณฑ์และแต้มพิเศษ
            threshold = settings.threshold_amount
            bonus_points = settings.bonus_points
        except LoyaltySetting.DoesNotExist:
            points_per_baht = Decimal('0.1') # กำหนดค่า default ให้เป็น Decimal
            threshold = Decimal('5000')
            bonus_points = 100
        
        # แปลง points_per_baht ให้เป็น Decimal ก่อนการคูณ
        # new_points = int(receipt.total_amount * Decimal(str(points_per_baht)))
        new_points = int(receipt.total_amount * points_per_baht)
        
        # เพิ่มเงื่อนไขสำหรับแต้มพิเศษ
        if receipt.total_amount >= threshold:
            new_points += bonus_points
        
        customer = receipt.customer
        customer.points += new_points
        customer.save()

@login_required
def loyalty_settings(request):
    store = request.user.store
    if not store:
        messages.error(request, "คุณยังไม่ได้ผูกกับร้านค้า กรุณาติดต่อผู้ดูแลระบบ")
        return redirect('dashboard')
    
    settings, created = LoyaltySetting.objects.get_or_create(store=store)

    if request.method == 'POST':
        form = LoyaltySettingForm(request.POST, instance=settings, store=store)
        if form.is_valid():
            form.save()
            messages.success(request, 'บันทึกการตั้งค่าระบบสะสมแต้มเรียบร้อยแล้ว')
            return redirect('loyalty_settings')
    else:
        form = LoyaltySettingForm(instance=settings, store=store)
    
    context = {
        'form': form
    }
    return render(request, 'loyalty/loyalty_settings.html', context)