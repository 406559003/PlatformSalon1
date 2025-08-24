# sales/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from .models import Receipt, ReceiptItem
from .forms import ReceiptForm, ReceiptItemFormset
from stock.models import Product
from customers.models import Customer
from loyalty.views import calculate_and_update_points
from services.models import Service
import pandas as pd
import matplotlib.pyplot as plt
import base64
from io import BytesIO
from django.contrib import messages

@login_required
def create_receipt(request):
    store = request.user.store
    if request.method == 'POST':
        receipt_form = ReceiptForm(request.POST, store=store)
        formset = ReceiptItemFormset(request.POST, form_kwargs={'store': store})
        
        if receipt_form.is_valid() and formset.is_valid():
            with transaction.atomic():
                # ตรวจสอบว่ามีรายการสินค้าในฟอร์มเซ็ตหรือไม่
                item_count = 0
                for form in formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        item_count += 1
                
                # ถ้าไม่มีรายการสินค้า ให้แสดง error message และไม่สร้างใบเสร็จ
                if item_count == 0:
                    messages.error(request, "กรุณาเพิ่มรายการสินค้าหรือบริการในใบเสร็จอย่างน้อยหนึ่งรายการ")
                    return redirect('create_receipt')
                
                # สร้างใบเสร็จหลัก
                receipt = receipt_form.save(commit=False)
                receipt.store = store
                receipt.total_amount = 0
                receipt.save()

                total_amount = 0
                for form in formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        product = form.cleaned_data.get('product')
                        quantity = form.cleaned_data.get('quantity')
                        price = form.cleaned_data.get('price')
                        service = form.cleaned_data.get('service')
                        
                        ReceiptItem.objects.create(
                            receipt=receipt,
                            product=product,
                            service=service,
                            price=price,
                            quantity=quantity
                        )
                        total_amount += price * quantity
                        
                        if product and quantity:
                            product.quantity -= quantity
                            product.save()

                receipt.total_amount = total_amount
                receipt.save()
                
                calculate_and_update_points(receipt)
                
            messages.success(request, "สร้างใบเสร็จเรียบร้อยแล้ว")
            return redirect('receipt_list')
    else:
        receipt_form = ReceiptForm(store=store)
        formset = ReceiptItemFormset(form_kwargs={'store': store})

    context = {
        'receipt_form': receipt_form,
        'formset': formset,
    }
    return render(request, 'sales/create_receipt.html', context)

# ... (ฟังก์ชันอื่น ๆ)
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
    return render(request, 'sales/sales_report.html', context)# sales/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from .models import Receipt, ReceiptItem
from .forms import ReceiptForm, ReceiptItemFormset
from stock.models import Product
from customers.models import Customer
from loyalty.views import calculate_and_update_points
from services.models import Service
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm # นำเข้าไลบรารีจัดการฟอนต์
import base64
from io import BytesIO
from django.contrib import messages

# ตั้งค่าฟอนต์สำหรับ matplotlib ให้รองรับภาษาไทย
# ตรวจสอบชื่อฟอนต์ที่ติดตั้งในระบบของคุณ
try:
    # หากคุณติดตั้ง Sarabun New ให้ใช้ชื่อนี้
    plt.rc('font', family='Sarabun')
    # หรือชื่อฟอนต์อื่นที่คุณติดตั้งไว้ใน Windows
    # plt.rc('font', family='Tahoma')
    plt.rcParams['axes.unicode_minus'] = False # แก้ปัญหาเครื่องหมายลบแสดงผลผิดพลาด
except Exception:
    pass

@login_required
def create_receipt(request):
    store = request.user.store
    if request.method == 'POST':
        receipt_form = ReceiptForm(request.POST, store=store)
        formset = ReceiptItemFormset(request.POST, form_kwargs={'store': store})
        
        if receipt_form.is_valid() and formset.is_valid():
            with transaction.atomic():
                item_count = 0
                for form in formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        item_count += 1
                
                if item_count == 0:
                    messages.error(request, "กรุณาเพิ่มรายการสินค้าหรือบริการในใบเสร็จอย่างน้อยหนึ่งรายการ")
                    return redirect('create_receipt')
                
                receipt = receipt_form.save(commit=False)
                receipt.store = store
                receipt.total_amount = 0
                receipt.save()

                total_amount = 0
                for form in formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        product = form.cleaned_data.get('product')
                        quantity = form.cleaned_data.get('quantity')
                        price = form.cleaned_data.get('price')
                        service = form.cleaned_data.get('service')
                        
                        ReceiptItem.objects.create(
                            receipt=receipt,
                            product=product,
                            service=service,
                            price=price,
                            quantity=quantity
                        )
                        total_amount += price * quantity
                        
                        if product and quantity:
                            product.quantity -= quantity
                            product.save()

                receipt.total_amount = total_amount
                receipt.save()
                
                calculate_and_update_points(receipt)
                
            messages.success(request, "สร้างใบเสร็จเรียบร้อยแล้ว")
            return redirect('receipt_list')
    else:
        receipt_form = ReceiptForm(store=store)
        formset = ReceiptItemFormset(form_kwargs={'store': store})

    context = {
        'receipt_form': receipt_form,
        'formset': formset,
    }
    return render(request, 'sales/create_receipt.html', context)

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