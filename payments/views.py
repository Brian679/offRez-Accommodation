from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import AdminFeePayment
from .serializers import AdminFeePaymentSerializer
from accommodations.models import University

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_admin_fee_payment(request):
    """Submit admin fee payment confirmation"""
    university_id = request.data.get('university_id')
    number_of_students = request.data.get('number_of_students', 1)
    payment_confirmation = request.data.get('payment_confirmation')
    
    if not all([university_id, payment_confirmation]):
        return Response({
            'error': 'Missing required fields: university_id, payment_confirmation'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        university = University.objects.get(id=university_id)
    except University.DoesNotExist:
        return Response({'error': 'University not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Calculate total amount
    amount = university.admin_fee_per_head * int(number_of_students)
    
    # Create payment record
    payment = AdminFeePayment.objects.create(
        user=request.user,
        university=university,
        amount=amount,
        number_of_students=number_of_students,
        payment_confirmation=payment_confirmation,
        status='pending'
    )
    
    return Response({
        'message': 'Payment confirmation submitted successfully. Awaiting admin approval.',
        'payment': AdminFeePaymentSerializer(payment).data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_admin_fee_status(request):
    """Check if user has paid admin fee and for which university"""
    user = request.user
    return Response({
        'admin_fee_paid': user.admin_fee_paid,
        'university': user.admin_fee_university.name if user.admin_fee_university else None,
        'university_id': user.admin_fee_university.id if user.admin_fee_university else None,
        'remaining_contacts': user.admin_fee_valid_for
    })


class AdminFeePaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AdminFeePaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Users can only see their own payments
        return AdminFeePayment.objects.filter(user=self.request.user)
