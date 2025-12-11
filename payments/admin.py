from django.contrib import admin
from .models import AdminFeePayment

@admin.register(AdminFeePayment)
class AdminFeePaymentAdmin(admin.ModelAdmin):
    list_display = ['user', 'university', 'amount', 'number_of_students', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'university']
    search_fields = ['user__username', 'user__email', 'payment_confirmation']
    actions = ['approve_payments', 'reject_payments']
    
    def approve_payments(self, request, queryset):
        for payment in queryset:
            payment.status = 'approved'
            payment.save()
            # Update user's admin fee status
            user = payment.user
            user.admin_fee_paid = True
            user.admin_fee_university = payment.university
            user.admin_fee_valid_for = 3  # Valid for 3 contacts
            user.save()
        self.message_user(request, f"{queryset.count()} payments approved.")
    approve_payments.short_description = "Approve selected payments"
    
    def reject_payments(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f"{queryset.count()} payments rejected.")
    reject_payments.short_description = "Reject selected payments"
