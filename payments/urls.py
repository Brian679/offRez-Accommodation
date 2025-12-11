from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AdminFeePaymentViewSet, submit_admin_fee_payment, check_admin_fee_status

router = DefaultRouter()
router.register(r'payments', AdminFeePaymentViewSet, basename='admin-fee-payment')

urlpatterns = [
    path('', include(router.urls)),
    path('submit/', submit_admin_fee_payment, name='submit_payment'),
    path('status/', check_admin_fee_status, name='payment_status'),
]
