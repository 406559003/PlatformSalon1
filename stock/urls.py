# stock/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # URL สำหรับแสดงรายการสินค้า
    path('products/', views.product_list, name='product_list'),
    
    # URL สำหรับเพิ่มสินค้าใหม่ (เปลี่ยนชื่อจาก 'add_product' เป็น 'create_product')
    path('products/add/', views.create_product, name='create_product'),
    
    # URL สำหรับแก้ไขข้อมูลสินค้า (เพิ่มบรรทัดนี้)
    # <int:pk> เป็นตัวแปรที่ใช้รับค่า Primary Key ของสินค้าที่ต้องการแก้ไข
    path('products/update/<int:pk>/', views.update_product, name='update_product'),
]