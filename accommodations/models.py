from django.db import models
from django.conf import settings

class University(models.Model):
    name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    admin_fee_per_head = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Universities"

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='Zimbabwe')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Cities"

    def __str__(self):
        return self.name


class Accommodation(models.Model):
    ACCOMMODATION_TYPE_CHOICES = (
        ('student', 'Student Accommodation'),
        ('long_term', 'Long-term Accommodation'),
        ('short_term', 'Short-term Accommodation'),
        ('real_estate', 'Real Estate'),
        ('resort', 'Resort'),
        ('shop', 'Shop to Rent'),
    )
    
    GENDER_TYPE_CHOICES = (
        ('boys', 'Boys Only'),
        ('girls', 'Girls Only'),
        ('mixed', 'Mixed Gender'),
        ('all', 'All'),
    )
    
    ROOM_TYPE_CHOICES = (
        ('single', 'Single Room'),
        ('sharing2', '2 Sharing'),
        ('sharing3', '3 Sharing'),
        ('sharing4', '4 Sharing'),
    )

    # Basic Info
    title = models.CharField(max_length=200)
    description = models.TextField()
    accommodation_type = models.CharField(max_length=20, choices=ACCOMMODATION_TYPE_CHOICES)
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='properties')
    
    # Location
    university = models.ForeignKey(University, null=True, blank=True, on_delete=models.SET_NULL)
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    distance_to_campus = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Distance in km")
    
    # Property Details
    price = models.DecimalField(max_digits=10, decimal_places=2)
    gender_type = models.CharField(max_length=10, choices=GENDER_TYPE_CHOICES, default='all')
    room_type = models.CharField(max_length=10, choices=ROOM_TYPE_CHOICES, default='single')
    overnight_allowed = models.BooleanField(default=False)
    available_spaces = models.IntegerField(default=1)
    
    # Contact Details (only visible after admin fee payment)
    house_number = models.CharField(max_length=50)
    landlord_phone = models.CharField(max_length=20)
    caretaker_phone = models.CharField(max_length=20, blank=True)
    
    # Admin & Status
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews:
            return sum([review.rating for review in reviews]) / len(reviews)
        return 0


class AccommodationImage(models.Model):
    accommodation = models.ForeignKey(Accommodation, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='accommodations/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.accommodation.title}"


class Review(models.Model):
    accommodation = models.ForeignKey(Accommodation, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 stars
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['accommodation', 'user']

    def __str__(self):
        return f"{self.user.username} - {self.accommodation.title} ({self.rating} stars)"


class Amenity(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, blank=True)

    class Meta:
        verbose_name_plural = "Amenities"

    def __str__(self):
        return self.name


class AccommodationAmenity(models.Model):
    accommodation = models.ForeignKey(Accommodation, on_delete=models.CASCADE, related_name='amenities')
    amenity = models.ForeignKey(Amenity, on_delete=models.CASCADE)

    class Meta:
        unique_together = ['accommodation', 'amenity']

    def __str__(self):
        return f"{self.accommodation.title} - {self.amenity.name}"
