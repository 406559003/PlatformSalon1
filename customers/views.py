# customers/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Customer
from .forms import CustomerForm, CustomerLoginForm, SetPinForm
from sales.models import Receipt
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages
from django.http import HttpResponse

@login_required
def customer_list(request):
    """Displays a list of customers for the logged-in store."""
    store = request.user.store
    customers = Customer.objects.filter(store=store).order_by('name')
    return render(request, 'customers/customer_list.html', {'customers': customers})

@login_required
def add_customer(request):
    """Adds a new customer without a PIN."""
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            name = form.cleaned_data.get('name', '')
            store = request.user.store
            
            customer, created = Customer.objects.get_or_create(
                store=store, 
                phone_number=phone_number,
                defaults={'name': name}
            )

            if not created:
                messages.warning(request, f"ไม่สามารถเพิ่มลูกค้าได้: พบลูกค้าที่มีเบอร์ {phone_number} อยู่แล้ว")
                return redirect('customer_list')

            messages.success(request, "เพิ่มลูกค้าใหม่สำเร็จ")
            return redirect('customer_list')
    else:
        form = CustomerForm()
    
    return render(request, 'customers/add_customer.html', {'form': form})

@login_required
def edit_customer(request, pk):
    """Edits an existing customer's information."""
    customer = get_object_or_404(Customer, pk=pk, store=request.user.store)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "แก้ไขข้อมูลลูกค้าสำเร็จ")
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
        
    return render(request, 'customers/add_customer.html', {'form': form})

@login_required
def delete_customer(request, pk):
    """Deletes a customer."""
    customer = get_object_or_404(Customer, pk=pk, store=request.user.store)
    if request.method == 'POST':
        customer.delete()
        messages.success(request, "ลบลูกค้าสำเร็จ")
        return redirect('customer_list')
    return render(request, 'customers/customer_confirm_delete.html', {'customer': customer})

@login_required
def customer_detail(request, pk):
    """Displays a customer's detail and transaction history."""
    customer = get_object_or_404(Customer, pk=pk, store=request.user.store)
    receipts = Receipt.objects.filter(customer=customer)
    return render(request, 'customers/customer_detail.html', {'customer': customer, 'receipts': receipts})

# --- Customer Login and Dashboard ---
def customer_login(request):
    """View for customers to log in using phone number and PIN."""
    if request.method == 'POST':
        form = CustomerLoginForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            pin = form.cleaned_data['pin']
            try:
                customer = Customer.objects.get(phone_number=phone_number)
                
                # Check if the customer has a PIN set
                if not customer.pin:
                    # Temporarily store the customer's ID in the session
                    request.session['temp_customer_id'] = customer.id
                    return redirect('set_pin')
                
                # Check the PIN against the hashed value
                if customer.check_pin(pin):
                    request.session['customer_id'] = customer.id
                    messages.success(request, "เข้าสู่ระบบสำเร็จ")
                    return redirect('customer_dashboard')
                else:
                    messages.error(request, 'รหัส PIN ไม่ถูกต้อง')
            except Customer.DoesNotExist:
                messages.error(request, 'ไม่พบบัญชีผู้ใช้')
    else:
        form = CustomerLoginForm()
    return render(request, 'customers/customer_login.html', {'form': form})

def set_pin(request):
    """Allows a customer to set their PIN for the first time."""
    customer_id = request.session.get('temp_customer_id')
    if not customer_id:
        return redirect('customer_login')

    customer = get_object_or_404(Customer, pk=customer_id)
    
    if request.method == 'POST':
        form = SetPinForm(request.POST)
        if form.is_valid():
            pin = form.cleaned_data['pin1']
            customer.pin = make_password(pin)
            customer.save()
            
            # Transfer the customer ID to the main session key
            request.session['customer_id'] = customer.id
            del request.session['temp_customer_id']
            
            messages.success(request, 'ตั้งรหัส PIN สำเร็จแล้ว')
            return redirect('customer_dashboard')
    else:
        form = SetPinForm()
        
    return render(request, 'customers/set_pin.html', {'form': form, 'customer': customer})


def customer_dashboard(request):
    """Dashboard view for logged-in customers."""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        messages.error(request, 'กรุณาเข้าสู่ระบบ')
        return redirect('customer_login')
    
    customer = get_object_or_404(Customer, pk=customer_id)
    receipts = Receipt.objects.filter(customer=customer)
    
    return render(request, 'customers/customer_dashboard.html', {'customer': customer, 'receipts': receipts})

def customer_logout(request):
    """Logs out a customer by clearing their session."""
    if 'customer_id' in request.session:
        del request.session['customer_id']
        messages.info(request, "คุณออกจากระบบแล้ว")
    return redirect('customer_login')