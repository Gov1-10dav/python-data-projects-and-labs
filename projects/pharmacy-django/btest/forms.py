from django import forms
from .models import Pharmacy, Category, Medicine, Availability

class PharmacyForm(forms.ModelForm):
    class Meta:
        model = Pharmacy
        fields = ['number', 'address', 'metro_station']

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']

class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ['name', 'category', 'price', 'prescription']

class AvailabilityForm(forms.ModelForm):
    class Meta:
        model = Availability
        fields = ['pharmacy', 'medicine', 'package_count']
