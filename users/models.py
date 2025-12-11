from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('general', 'General User'),
        ('landlord', 'Landlord'),
    )
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='general')
    phone_number = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    admin_fee_paid = models.BooleanField(default=False)
    admin_fee_university = models.ForeignKey('accommodations.University', null=True, blank=True, on_delete=models.SET_NULL)
    admin_fee_valid_for = models.IntegerField(default=0)  # Number of remaining landlord contacts
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username} ({self.user_type})"
