from rest_framework import serializers
from .models import AdminFeePayment

class AdminFeePaymentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    university_name = serializers.CharField(source='university.name', read_only=True)
    
    class Meta:
        model = AdminFeePayment
        fields = '__all__'
        read_only_fields = ['user', 'status']
