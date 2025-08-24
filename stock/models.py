# stock/models.py
from django.db import models
from merchant.models import Store  # นำเข้าโมเดล Store

class Product(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=0)
    
    def __str__(self):
        return f'{self.name} ({self.store.store_name})'