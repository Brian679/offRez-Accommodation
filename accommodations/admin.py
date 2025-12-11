from django.contrib import admin
from .models import (
    University, City, Accommodation, AccommodationImage, 
    Review, Amenity, AccommodationAmenity
)

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'admin_fee_per_head', 'created_at']
    search_fields = ['name', 'city']


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'created_at']
    search_fields = ['name', 'country']


class AccommodationImageInline(admin.TabularInline):
    model = AccommodationImage
    extra = 1


class AccommodationAmenityInline(admin.TabularInline):
    model = AccommodationAmenity
    extra = 1


@admin.register(Accommodation)
class AccommodationAdmin(admin.ModelAdmin):
    list_display = ['title', 'accommodation_type', 'city', 'university', 'price', 'landlord', 'is_approved', 'created_at']
    list_filter = ['accommodation_type', 'is_approved', 'gender_type', 'room_type', 'city']
    search_fields = ['title', 'description', 'address']
    inlines = [AccommodationImageInline, AccommodationAmenityInline]
    actions = ['approve_accommodations', 'reject_accommodations']
    
    def approve_accommodations(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f"{queryset.count()} accommodations approved.")
    approve_accommodations.short_description = "Approve selected accommodations"
    
    def reject_accommodations(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, f"{queryset.count()} accommodations rejected.")
    reject_accommodations.short_description = "Reject selected accommodations"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'accommodation', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'accommodation__title', 'comment']


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']
    search_fields = ['name']
