# sales/autocomplete.py

from dal import autocomplete
from customers.models import Customer
from stock.models import Product
from services.models import Service
from django.db.models import Q
from django.http import JsonResponse

# =========================================================
# คลาสสำหรับ Autocomplete ของ Customer
# =========================================================
class CustomerAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        # ตรวจสอบการ authenticate และการมี Store
        if not self.request.user.is_authenticated or not hasattr(self.request.user, 'store'):
            return Customer.objects.none()

        store = self.request.user.store
        # กรองข้อมูลลูกค้าเฉพาะของร้านค้าปัจจุบัน
        qs = Customer.objects.filter(store=store).order_by('name')

        # ค้นหาตาม query
        if self.q:
            qs = qs.filter(Q(phone_number__icontains=self.q) | Q(name__icontains=self.q))
        
        return qs[:20]

    def get_result_label(self, result):
        label = result.name or result.phone_number
        if result.name and result.phone_number:
            label += f' ({result.phone_number})'
        return label


# =========================================================
# คลาสสำหรับ Autocomplete ของ Product
# =========================================================
class ProductAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated or not hasattr(self.request.user, 'store'):
            return Product.objects.none()

        store = self.request.user.store
        # กรองข้อมูลสินค้าเฉพาะของร้านค้าปัจจุบัน
        qs = Product.objects.filter(store=store).order_by('name')

        if self.q:
            qs = qs.filter(Q(name__icontains=self.q))
        
        return qs[:20]

    def get_result_label(self, result):
        label = result.name
        label += f' - ฿{result.price:,.2f}'
        label += f' (คงเหลือ: {result.quantity})'
        return label

    def get_results(self, context):
        results = super().get_results(context)
        
        # เพิ่มข้อมูลราคาใน response เพื่อใช้ใน JavaScript
        for result in results:
            # ค้นหาจาก object ที่ส่งมาจาก get_queryset
            product = Product.objects.get(pk=result['id'])
            result['price'] = float(product.price)
            
        return results


# =========================================================
# คลาสสำหรับ Autocomplete ของ Service
# =========================================================
class ServiceAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        if not self.request.user.is_authenticated or not hasattr(self.request.user, 'store'):
            return Service.objects.none()

        store = self.request.user.store
        qs = Service.objects.filter(store=store).order_by('name')

        if self.q:
            qs = qs.filter(Q(name__icontains=self.q))
        
        return qs[:20]

    def get_result_label(self, result):
        label = result.name
        label += f' - ฿{result.price:,.2f}'
        return label

    def get_results(self, context):
        results = super().get_results(context)
        
        # เพิ่มข้อมูลราคาใน response เพื่อใช้ใน JavaScript
        for result in results:
            # ค้นหาจาก object ที่ส่งมาจาก get_queryset
            service = Service.objects.get(pk=result['id'])
            result['price'] = float(service.price)
            
        return results