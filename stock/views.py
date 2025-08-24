# stock/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product
from .forms import ProductForm
from django.contrib import messages  # นำเข้า messages เพื่อการแจ้งเตือน

@login_required
def product_list(request):
    try:
        store = request.user.store
        products = Product.objects.filter(store=store).order_by('name')
        return render(request, 'stock/product_list.html', {'products': products})
    except AttributeError:
        # กรณีที่ผู้ใช้ไม่มีร้านค้าผูกอยู่
        messages.error(request, 'บัญชีผู้ใช้ของคุณไม่ได้ผูกกับร้านค้า กรุณาติดต่อผู้ดูแลระบบ')
        return redirect('dashboard')

@login_required
def create_product(request):
    try:
        store = request.user.store
    except AttributeError:
        messages.error(request, 'บัญชีผู้ใช้ของคุณไม่ได้ผูกกับร้านค้า กรุณาติดต่อผู้ดูแลระบบ')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()
            messages.success(request, 'เพิ่มสินค้าใหม่เรียบร้อยแล้ว')
            return redirect('product_list')
    else:
        form = ProductForm()

    return render(request, 'stock/product_form.html', {'form': form})

@login_required
def update_product(request, pk):
    try:
        store = request.user.store
        product = get_object_or_404(Product, pk=pk, store=store)
    except AttributeError:
        messages.error(request, 'บัญชีผู้ใช้ของคุณไม่ได้ผูกกับร้านค้า กรุณาติดต่อผู้ดูแลระบบ')
        return redirect('dashboard')

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'อัปเดตข้อมูลสินค้าเรียบร้อยแล้ว')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)

    return render(request, 'stock/update_product.html', {'form': form, 'product': product})