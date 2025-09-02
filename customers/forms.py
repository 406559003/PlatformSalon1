# customers/forms.py
from django import forms
from .models import Customer

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone_number']
        # ... (widgets and other settings)

# ฟอร์มสำหรับลูกค้าใช้ล็อกอิน
class CustomerLoginForm(forms.Form):
    phone_number = forms.CharField(
        label="เบอร์โทรศัพท์", 
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    pin = forms.CharField(
        label="รหัส PIN 4 หลัก", 
        max_length=4, 
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

# ฟอร์มใหม่สำหรับตั้ง PIN
class SetPinForm(forms.Form):
    pin1 = forms.CharField(
        label="ตั้งรหัส PIN ใหม่",
        max_length=4,
        min_length=4,
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    pin2 = forms.CharField(
        label="ยืนยันรหัส PIN",
        max_length=4,
        min_length=4,
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        pin1 = cleaned_data.get('pin1')
        pin2 = cleaned_data.get('pin2')

        if pin1 and pin2 and pin1 != pin2:
            self.add_error('pin2', 'รหัส PIN ไม่ตรงกัน')
            
        return cleaned_data