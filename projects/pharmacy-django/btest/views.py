from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Availability, Pharmacy, Category, Medicine
from .forms import PharmacyForm, CategoryForm, MedicineForm, AvailabilityForm

@login_required
def pharmacy_list(request):
    pharmacies = Pharmacy.objects.all()
    return render(request, "btest/pharmacy_list.html", {"pharmacies": pharmacies})


@login_required
def pharmacy_detail(request, pharmacy_id):
    pharmacy = get_object_or_404(Pharmacy, id=pharmacy_id)
    availabilities = Availability.objects.filter(pharmacy=pharmacy)

    return render(
        request,
        "btest/pharmacy_detail.html",
        {"pharmacy": pharmacy, "availabilities": availabilities},
    )

@login_required
def custom_admin(request):
    pharmacies = Pharmacy.objects.all()
    
    if request.method == 'POST':
        form = PharmacyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('custom_admin')
    else:
        form = PharmacyForm()
        
    return render(request, 'btest/custom_admin.html', {'form': form, 'pharmacies': pharmacies})

@login_required
def delete_pharmacy(request, pharmacy_id):
    pharmacy = get_object_or_404(Pharmacy, id=pharmacy_id)
    pharmacy.delete()
    return redirect('custom_admin')

@login_required
def edit_pharmacy(request, pharmacy_id):
    pharmacy = get_object_or_404(Pharmacy, id=pharmacy_id)
    
    if request.method == 'POST':
        form = PharmacyForm(request.POST, instance=pharmacy)
        if form.is_valid():
            form.save()
            return redirect('custom_admin')
    else:
        form = PharmacyForm(instance=pharmacy)
        
    return render(request, 'btest/edit_pharmacy.html', {'form': form, 'pharmacy': pharmacy})

@login_required
def custom_admin_categories(request):
    categories = Category.objects.all()
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_categories')
    else:
        form = CategoryForm()
        
    return render(request, 'btest/custom_admin_categories.html', {'form': form, 'categories': categories})

@login_required
def edit_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_categories')
    else:
        form = CategoryForm(instance=category)
        
    return render(request, 'btest/edit_category.html', {'form': form, 'category': category})

@login_required
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    category.delete()
    return redirect('custom_admin_categories')

@login_required
def custom_admin_medicines(request):
    medicines = Medicine.objects.all()
    
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_medicines')
    else:
        form = MedicineForm()
        
    return render(request, 'btest/custom_admin_medicines.html', {'form': form, 'medicines': medicines})

@login_required
def edit_medicine(request, medicine_id):
    medicine = get_object_or_404(Medicine, id=medicine_id)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_medicines')
    else:
        form = MedicineForm(instance=medicine)
    return render(request, 'btest/edit_medicine.html', {'form': form, 'medicine': medicine})

@login_required
def delete_medicine(request, medicine_id):
    medicine = get_object_or_404(Medicine, id=medicine_id)
    medicine.delete()
    return redirect('custom_admin_medicines')

@login_required
def custom_admin_availability(request):
    availabilities = Availability.objects.all()
    
    if request.method == 'POST':
        form = AvailabilityForm(request.POST)
        if form.is_valid():
            pharmacy = form.cleaned_data['pharmacy']
            medicine = form.cleaned_data['medicine']
            package_count = form.cleaned_data['package_count']

            existing_item = Availability.objects.filter(pharmacy=pharmacy, medicine=medicine).first()

            if existing_item:
                existing_item.package_count += package_count
                existing_item.save()
            else:
                form.save()
                
            return redirect('custom_admin_availability')
    else:
        form = AvailabilityForm()
        
    return render(request, 'btest/custom_admin_availability.html', {'form': form, 'availabilities': availabilities})

@login_required
def edit_availability(request, item_id):
    item = get_object_or_404(Availability, id=item_id)
    if request.method == 'POST':
        form = AvailabilityForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_availability')
    else:
        form = AvailabilityForm(instance=item)
    return render(request, 'btest/edit_availability.html', {'form': form, 'item': item})

@login_required
def delete_availability(request, item_id):
    item = get_object_or_404(Availability, id=item_id)
    item.delete()
    return redirect('custom_admin_availability')