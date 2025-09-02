# sales/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from .models import Receipt, ReceiptItem
from .forms import ReceiptForm, ProductReceiptItemFormset, ServiceReceiptItemFormset # นำเข้า Formset ที่แยกแล้ว
from stock.models import Product
from customers.models import Customer
from loyalty.views import calculate_and_update_points
from services.models import Service
from coupons.models import Coupon, UsedCoupon
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import base64
from io import BytesIO
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal # เพิ่มการนำเข้า Decimal เพื่อความแม่นยำทางการเงิน

# ตั้งค่าฟอนต์สำหรับ matplotlib ให้รองรับภาษาไทย
try:
    plt.rc('font', family='Sarabun')
    plt.rcParams['axes.unicode_minus'] = False
except Exception:
    pass

@login_required
def create_receipt(request):
    store = request.user.store
    if not store:
        messages.error(request, "คุณยังไม่ได้ผูกกับร้านค้า กรุณาติดต่อผู้ดูแลระบบ")
        return redirect('dashboard')
    
    if request.method == 'POST':
        receipt_form = ReceiptForm(request.POST)
        formset_products = ProductReceiptItemFormset(request.POST, prefix='products')
        formset_services = ServiceReceiptItemFormset(request.POST, prefix='services')
        coupon_code = request.POST.get('coupon_code')

        if receipt_form.is_valid() and formset_products.is_valid() and formset_services.is_valid():
            with transaction.atomic():
                discount_amount = Decimal('0.00')
                coupon = None
                if coupon_code:
                    try:
                        coupon = Coupon.objects.get(code=coupon_code, store=store, is_active=True, valid_to__gte=timezone.now())
                        discount_amount = coupon.discount_amount
                    except Coupon.DoesNotExist:
                        messages.error(request, 'รหัสคูปองไม่ถูกต้องหรือไม่สามารถใช้งานได้')
                        return redirect('create_receipt')

                receipt = receipt_form.save(commit=False)
                receipt.store = store
                receipt.total_amount = Decimal('0.00')
                receipt.save()

                total_amount = Decimal('0.00')

                # Process product items
                for form in formset_products:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        product = form.cleaned_data.get('product')
                        quantity = form.cleaned_data.get('quantity')
                        price = form.cleaned_data.get('price')
                        
                        ReceiptItem.objects.create(
                            receipt=receipt,
                            product=product,
                            price=price,
                            quantity=quantity
                        )
                        total_amount += price * quantity
                        
                        if product and quantity:
                            product.quantity -= quantity
                            product.save()

                # Process service items
                for form in formset_services:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        service = form.cleaned_data.get('service')
                        quantity = form.cleaned_data.get('quantity')
                        price = form.cleaned_data.get('price')
                        
                        ReceiptItem.objects.create(
                            receipt=receipt,
                            service=service,
                            price=price,
                            quantity=quantity
                        )
                        total_amount += price * quantity

                receipt.total_amount = total_amount - discount_amount
                receipt.save()
                
                # Create a record of the used coupon after a successful transaction
                if coupon:
                    UsedCoupon.objects.create(
                        store=store,
                        coupon=coupon,
                        receipt=receipt,
                        customer=receipt.customer
                    )
                
                calculate_and_update_points(receipt)
                
            messages.success(request, "สร้างใบเสร็จเรียบร้อยแล้ว")
            return redirect('receipt_detail', pk=receipt.pk) # เปลี่ยนไปหน้า detail เพื่อแสดงผลลัพธ์
    else:
        receipt_form = ReceiptForm(store=store)
        formset_products = ProductReceiptItemFormset(prefix='products')
        formset_services = ServiceReceiptItemFormset(prefix='services')

    context = {
        'receipt_form': receipt_form,
        'formset_products': formset_products, # เปลี่ยนชื่อ formset เป็น formset_products
        'formset_services': formset_services, # เพิ่ม formset_services
    }
    return render(request, 'sales/create_receipt.html', context)

# โค้ดส่วนอื่น ๆ ที่ไม่เกี่ยวข้องกับการแก้ไข
@login_required
def receipt_list(request):
    store = request.user.store
    receipts = Receipt.objects.filter(store=store).order_by('-created_at')
    return render(request, 'sales/receipt_list.html', {'receipts': receipts})

@login_required
def receipt_detail(request, pk):
    receipt = get_object_or_404(Receipt, pk=pk, store=request.user.store)
    items = ReceiptItem.objects.filter(receipt=receipt)
    context = {
        'receipt': receipt,
        'items': items,
    }
    return render(request, 'sales/receipt_detail.html', context)

@login_required
def sales_report(request):
    store = request.user.store
    receipts = Receipt.objects.filter(store=store).order_by('created_at')
    
    if not receipts.exists():
        context = {
            'total_sales': 0,
            'total_transactions': 0,
            'daily_sales_graph': None,
        }
        return render(request, 'sales/sales_report.html', context)
    
    df = pd.DataFrame(list(receipts.values('created_at', 'total_amount')))
    df['total_amount'] = pd.to_numeric(df['total_amount'], errors='coerce')
    df['created_at'] = pd.to_datetime(df['created_at'])
    df.set_index('created_at', inplace=True)
    
    daily_sales = df['total_amount'].resample('D').sum()
    daily_sales = daily_sales.fillna(0)
    
    if daily_sales.empty:
        context = {
            'total_sales': 0,
            'total_transactions': 0,
            'daily_sales_graph': None,
        }
        return render(request, 'sales/sales_report.html', context)

    buf = BytesIO()
    plt.figure(figsize=(10, 6))
    daily_sales.plot(kind='bar', color='skyblue')
    plt.title('ยอดขายรายวัน')
    plt.xlabel('วันที่')
    plt.ylabel('ยอดขาย (บาท)')
    plt.tight_layout()
    plt.savefig(buf, format='png')
    plt.close()
    
    graph_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    
    total_sales = receipts.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_transactions = receipts.count()

    context = {
        'total_sales': total_sales,
        'total_transactions': total_transactions,
        'daily_sales_graph': graph_base64,
    }
    return render(request, 'sales/sales_report.html', context)