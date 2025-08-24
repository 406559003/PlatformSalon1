# sales/forms.py
from django import forms
from dal import autocomplete
from django.forms import formset_factory
from .models import Receipt, ReceiptItem
from stock.models import Product
from customers.models import Customer
from services.models import Service
from django.core.exceptions import ValidationError

# ====================
# ฟอร์มหลักสำหรับใบเสร็จ (ReceiptForm)
# ====================
class ReceiptForm(forms.ModelForm):
    customer = forms.ModelChoiceField(
        queryset=Customer.objects.none(),
        widget=autocomplete.ModelSelect2(url='customer-autocomplete'),
        label="ลูกค้า",
        empty_label="เลือกลูกค้า..."
    )

    class Meta:
        model = Receipt
        fields = ['customer']

    def __init__(self, *args, **kwargs):
        store = kwargs.pop('store', None)
        super().__init__(*args, **kwargs)

        if store:
            self.fields['customer'].queryset = Customer.objects.filter(store=store).order_by('name')


# ====================
# ฟอร์มสำหรับรายการในใบเสร็จ (ReceiptItemForm)
# ====================
class ReceiptItemForm(forms.ModelForm):
    # ใช้ autocomplete เพื่อค้นหาสินค้า
    product = forms.ModelChoiceField(
        queryset=Product.objects.none(),
        widget=autocomplete.ModelSelect2(
            url='product-autocomplete',
            attrs={
                'data-placeholder': 'พิมพ์เพื่อค้นหาสินค้า...',
                'data-minimum-input-length': 1,
            }
        ),
        required=False,
        label='สินค้า',
        empty_label="เลือกสินค้า..."
    )
    
    # ใช้ autocomplete เพื่อค้นหาบริการ
    service = forms.ModelChoiceField(
        queryset=Service.objects.none(),
        widget=autocomplete.ModelSelect2(
            url='service-autocomplete',
            attrs={
                'data-placeholder': 'พิมพ์เพื่อค้นหาบริการ...',
                'data-minimum-input-length': 1,
            }
        ),
        required=False,
        label='บริการ',
        empty_label="เลือกบริการ..."
    )
    
    # ฟิลด์ price
    price = forms.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        label='ราคา',
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'ราคา', 
            'class': 'form-control',
            'step': '0.01',
            'min': '0'
        })
    )
    
    # ฟิลด์ quantity
    quantity = forms.IntegerField(
        label='จำนวน',
        initial=1,
        min_value=1,
        widget=forms.NumberInput(attrs={
            'placeholder': 'จำนวน', 
            'class': 'form-control',
            'min': '1'
        })
    )
    
    class Meta:
        model = ReceiptItem
        fields = ['product', 'service', 'price', 'quantity']

    def __init__(self, *args, **kwargs):
        store = kwargs.pop('store', None)
        super().__init__(*args, **kwargs)

        if store:
            self.fields['product'].queryset = Product.objects.filter(store=store).order_by('name')
            self.fields['service'].queryset = Service.objects.filter(store=store).order_by('name')

    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        service = cleaned_data.get('service')
        
        # ตรวจสอบว่าต้องเลือกอย่างใดอย่างหนึ่งเท่านั้น
        if product and service:
            raise forms.ValidationError('กรุณาเลือกเฉพาะสินค้าหรือบริการเท่านั้น ไม่ควรเลือกทั้งคู่')
        
        # ถ้าไม่มีการเลือกเลย ถือว่าฟอร์มว่างเปล่า (formsets จะจัดการ)
        if not product and not service:
            return cleaned_data
        
        # ถ้าเลือกสินค้า ให้กำหนดราคาและบริการ
        if product:
            cleaned_data['price'] = product.price
            cleaned_data['service'] = None
        
        # ถ้าเลือกบริการ ให้กำหนดราคาและสินค้า
        if service:
            cleaned_data['price'] = service.price
            cleaned_data['product'] = None
        
        return cleaned_data

# ====================
# Formset สำหรับจัดการหลายรายการในใบเสร็จ
# ====================
ReceiptItemFormset = formset_factory(
    ReceiptItemForm, 
    extra=1, 
    can_delete=True,
    min_num=1,
    validate_min=True
)