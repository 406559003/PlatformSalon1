# customers/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Customer
from .forms import CustomerForm
from sales.models import Receipt

@login_required
def customer_list(request):
    """Displays a list of customers for the logged-in store."""
    store = request.user.store
    customers = Customer.objects.filter(store=store).order_by('name')
    return render(request, 'customers/customer_list.html', {'customers': customers})

@login_required
def add_customer(request):
    """Adds a new customer to the store's database."""
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.store = request.user.store
            customer.save()
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'customers/customer_form.html', {'form': form})

# customers/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Customer
from .forms import CustomerForm

# ... ฟังก์ชัน product_list และ add_product ที่มีอยู่แล้ว

@login_required
def edit_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk, store=request.user.store)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'customers/customer_form.html', {'form': form})

@login_required
def delete_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk, store=request.user.store)
    if request.method == 'POST':
        customer.delete()
        return redirect('customer_list')
    return render(request, 'customers/customer_confirm_delete.html', {'customer': customer})

@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk, store=request.user.store)
    receipts = Receipt.objects.filter(customer=customer)
    return render(request, 'customers/customer_detail.html', {'customer': customer, 'receipts': receipts})