# loyalty/forms.py
from django import forms
from .models import LoyaltySetting
from django.core.exceptions import ValidationError

class LoyaltySettingForm(forms.ModelForm):
    baht_per_point = forms.IntegerField(
        label='จำนวนบาทที่ใช้จ่ายต่อ 1 แต้ม',
        min_value=1,
    )
    # เพิ่ม 2 บรรทัดนี้
    threshold_amount = forms.IntegerField(label='ยอดใช้จ่ายขั้นต่ำสำหรับแต้มพิเศษ', min_value=0)
    bonus_points = forms.IntegerField(label='จำนวนแต้มพิเศษที่ได้รับ', min_value=0)

    class Meta:
        model = LoyaltySetting
        fields = []

    def __init__(self, *args, **kwargs):
        self.store = kwargs.pop('store', None)
        instance = kwargs.get('instance')
        super().__init__(*args, **kwargs)
        
        if instance:
            if instance.points_per_baht:
                try:
                    self.initial['baht_per_point'] = int(1 / instance.points_per_baht)
                except (ZeroDivisionError, ValueError):
                    self.initial['baht_per_point'] = 10
            # เพิ่มการกำหนดค่าเริ่มต้นสำหรับฟิลด์ใหม่
            self.initial['threshold_amount'] = instance.threshold_amount
            self.initial['bonus_points'] = instance.bonus_points
        else:
            self.initial['baht_per_point'] = 10
            self.initial['threshold_amount'] = 5000
            self.initial['bonus_points'] = 100

    def clean_baht_per_point(self):
        baht_per_point = self.cleaned_data['baht_per_point']
        if baht_per_point <= 0:
            raise forms.ValidationError('กรุณากรอกตัวเลขที่มากกว่า 0')
        return baht_per_point

    def save(self, commit=True):
        if not self.store:
            raise ValueError("LoyaltySettingForm requires a 'store' instance to save.")

        settings, created = LoyaltySetting.objects.get_or_create(
            store=self.store,
            defaults={
                'points_per_baht': 1 / float(self.cleaned_data['baht_per_point']),
                # เพิ่มฟิลด์ใหม่
                'threshold_amount': self.cleaned_data['threshold_amount'],
                'bonus_points': self.cleaned_data['bonus_points'],
            }
        )
        
        if not created:
            settings.points_per_baht = 1 / float(self.cleaned_data['baht_per_point'])
            # อัปเดตฟิลด์ใหม่
            settings.threshold_amount = self.cleaned_data['threshold_amount']
            settings.bonus_points = self.cleaned_data['bonus_points']
            if commit:
                settings.save()

        return settings