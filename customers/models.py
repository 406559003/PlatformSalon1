# customers/models.py
from django.db import models
from django.contrib.auth.hashers import check_password
from merchant.models import Store

class Customer(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, blank=True, null=True)
    phone_number = models.CharField(max_length=20, unique=True)
    points = models.IntegerField(default=0)
    last_visit = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)
    
    # เพิ่มฟิลด์สำหรับเก็บ PIN
    # ควรใช้ Hashing เพื่อเก็บรหัส PIN อย่างปลอดภัย
    pin = models.CharField(max_length=128, blank=True, null=True)

    def __str__(self):
        return self.name or self.phone_number

    # เพิ่มเมธอดสำหรับตรวจสอบ PIN
    def check_pin(self, raw_pin):
        return check_password(raw_pin, self.pin)