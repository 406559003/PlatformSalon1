# merchant/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.db import transaction
from .models import Store

# ใช้ get_user_model() เพื่อให้โค้ดมีความยืดหยุ่นมากขึ้น
User = get_user_model()

class StoreSignUpForm(UserCreationForm):
    store_name = forms.CharField(max_length=255, required=True, label='ชื่อร้านค้า')
    # ลบ email = forms.EmailField(required=True) ออก เนื่องจาก UserCreationForm มีอยู่แล้ว

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email') + UserCreationForm.Meta.fields[2:]

    @transaction.atomic
    def save(self, commit=True):
        # 1. บันทึกโมเดล User โดยใช้ UserCreationForm
        user = super().save(commit=True)
        
        # 2. สร้างโมเดล Store และเชื่อมโยงกับ User
        if user:
            store = Store.objects.create(
                # ใช้ชื่อฟิลด์ที่ถูกต้องตามที่กำหนดในโมเดล Store
                user=user, 
                store_name=self.cleaned_data.get('store_name'),
                is_approved=False
            )
        return user