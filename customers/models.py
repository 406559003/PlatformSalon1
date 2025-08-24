# customers/models.py
from django.db import models
from merchant.models import Store

class Customer(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, blank=True, null=True)
    phone_number = models.CharField(max_length=20)
    points = models.IntegerField(default=0) 
    last_visit = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.name or self.phone_number