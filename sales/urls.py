# sales/urls.py
from django.urls import path
from . import views
from .autocomplete import CustomerAutocomplete, ProductAutocomplete, ServiceAutocomplete

urlpatterns = [
    path('receipts/', views.receipt_list, name='receipt_list'),
    path('receipts/create/', views.create_receipt, name='create_receipt'),
    path('receipts/<int:pk>/', views.receipt_detail, name='receipt_detail'),
    
    # URL สำหรับรายงานการขาย
    path('reports/', views.sales_report, name='sales_report'),

    # URL สำหรับ Autocomplete
    path('customer-autocomplete/', CustomerAutocomplete.as_view(), name='customer-autocomplete'),
    path('product-autocomplete/', ProductAutocomplete.as_view(), name='product-autocomplete'),
    path('service-autocomplete/', ServiceAutocomplete.as_view(), name='service-autocomplete'),
]