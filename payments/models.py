from django.db import models
from django.conf import settings

class AdminFeePayment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='admin_fee_payments')
    university = models.ForeignKey('accommodations.University', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    number_of_students = models.IntegerField(default=1)
    payment_confirmation = models.TextField()
    ecocash_number = models.CharField(max_length=20, default='0781196541')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.university.name} - ${self.amount} ({self.status})"

    class Meta:
        ordering = ['-created_at']
