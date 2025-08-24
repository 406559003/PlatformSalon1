# sales/models.py
from django.db import models
from django.db.models import Max # Import Max for aggregation
from merchant.models import Store
from customers.models import Customer
from stock.models import Product
from services.models import Service # Import Service model

class Receipt(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Add a new field for the store-specific receipt number
    receipt_number = models.IntegerField(null=True, blank=True)
    
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        # Use the new receipt_number field for a more meaningful display
        return f'Receipt #{self.receipt_number} from {self.store.store_name}'

    def save(self, *args, **kwargs):
        # Automatically generate the receipt number for new records
        if not self.receipt_number:
            # Find the highest receipt number for the current store
            last_receipt = Receipt.objects.filter(
                store=self.store
            ).aggregate(max_number=Max('receipt_number'))
            
            # Set the new receipt number
            max_number = last_receipt.get('max_number')
            if max_number is None:
                self.receipt_number = 1
            else:
                self.receipt_number = max_number + 1
        
        super().save(*args, **kwargs)

class ReceiptItem(models.Model):
    receipt = models.ForeignKey(Receipt, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=1)

    def __str__(self):
        return f'{self.product or self.service} (x{self.quantity})'