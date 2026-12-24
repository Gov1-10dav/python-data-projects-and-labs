from django.contrib import admin
from .models import Pharmacy, Category, Medicine, Availability

class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'prescription')
    search_fields = ('name', 'manufacturer')

class PharmacyAdmin(admin.ModelAdmin):
    list_display = ('number', 'address', 'metro_station')
    search_fields = ('number', 'address', 'metro_station')

class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('medicine', 'pharmacy', 'package_count')


admin.site.register(Pharmacy, PharmacyAdmin)
admin.site.register(Category)
admin.site.register(Medicine, MedicineAdmin)
admin.site.register(Availability, AvailabilityAdmin)
