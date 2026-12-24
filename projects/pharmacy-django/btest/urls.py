from django.urls import path
from . import views

# ссылки и их вывод
urlpatterns = [
    path("", views.pharmacy_list, name="pharmacy_list"),
    path("pharmacy/<int:pharmacy_id>/", views.pharmacy_detail, name="pharmacy_detail"),
    path('dashboard/', views.custom_admin, name='custom_admin'),
    path('dashboard/delete/<int:pharmacy_id>/', views.delete_pharmacy, name='delete_pharmacy'),
    path('dashboard/edit/<int:pharmacy_id>/', views.edit_pharmacy, name='edit_pharmacy'),
    path('dashboard/categories/', views.custom_admin_categories, name='custom_admin_categories'),
    path('dashboard/categories/edit/<int:category_id>/', views.edit_category, name='edit_category'),
    path('dashboard/categories/delete/<int:category_id>/', views.delete_category, name='delete_category'),
    path('dashboard/medicines/', views.custom_admin_medicines, name='custom_admin_medicines'),
    path('dashboard/medicines/edit/<int:medicine_id>/', views.edit_medicine, name='edit_medicine'),
    path('dashboard/medicines/delete/<int:medicine_id>/', views.delete_medicine, name='delete_medicine'),
    path('dashboard/availability/', views.custom_admin_availability, name='custom_admin_availability'),
    path('dashboard/availability/edit/<int:item_id>/', views.edit_availability, name='edit_availability'),
    path('dashboard/availability/delete/<int:item_id>/', views.delete_availability, name='delete_availability'),
]
