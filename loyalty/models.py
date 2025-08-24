from django.db import models

class LoyaltySetting(models.Model):
    store = models.OneToOneField(
        'merchant.Store',
        on_delete=models.CASCADE,
        related_name='loyalty_setting'
    )
    points_per_baht = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=0.1
    )
    # เพิ่ม 2 บรรทัดนี้
    threshold_amount = models.IntegerField(default=5000)
    bonus_points = models.IntegerField(default=100)

    def __str__(self):
        return f"Loyalty Settings for {self.store.name}"