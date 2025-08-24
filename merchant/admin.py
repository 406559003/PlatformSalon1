# merchant/admin.py
from django.contrib import admin
from .models import Store

# ต้องลงทะเบียนโมเดล Store ก่อนถึงจะเรียกใช้ได้
@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    # เพิ่ม 'last_login' เข้าไปใน list_display
    list_display = ['store_name', 'user', 'is_approved', 'last_login', 'created_at']
    list_filter = ['is_approved']
    list_editable = ['is_approved']
    
    # เพิ่มฟังก์ชันเพื่อดึงข้อมูล last_login จากโมเดล User
    def last_login(self, obj):
        return obj.user.last_login

    last_login.short_description = 'Last Login'