# myproject/urls.py
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from myhome import views as home_views
from merchant import views as merchant_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_views.landing_page, name='landing_page'),
    path('signup/', merchant_views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='merchant/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing_page'), name='logout'),
    path('dashboard/', merchant_views.dashboard, name='dashboard'),
    path('stock/', include('stock.urls')),
    path('customers/', include('customers.urls')),
    path('sales/', include('sales.urls')),
    path('coupons/', include('coupons.urls')),
    path('loyalty/', include('loyalty.urls')),
    
    # เพิ่มบรรทัดนี้เพื่อรวม URL ของแอป services
    path('services/', include('services.urls')),
]