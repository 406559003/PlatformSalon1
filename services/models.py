# services/models.py
from django.db import models
from merchant.models import Store

class Service(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    duration_minutes = models.IntegerField(default=30)
    is_active = models.BooleanField(default=True)


    def __str__(self):
        return self.name