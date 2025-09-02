# customers/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # URLs สำหรับการจัดการลูกค้าของพนักงาน
    path('', views.customer_list, name='customer_list'),
    path('add/', views.add_customer, name='add_customer'),
    path('<int:pk>/edit/', views.edit_customer, name='edit_customer'),
    path('<int:pk>/delete/', views.delete_customer, name='delete_customer'),
    path('<int:pk>/', views.customer_detail, name='customer_detail'),
    
    # URLs สำหรับการเข้าใช้งานของลูกค้า
    path('login/', views.customer_login, name='customer_login'),
    path('set-pin/', views.set_pin, name='set_pin'),
    path('dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('logout/', views.customer_logout, name='customer_logout'),
]