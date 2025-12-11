from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from django.db.models import Q
from .models import (
    University, City, Accommodation, AccommodationImage, 
    Review, Amenity
)
from .serializers import (
    UniversitySerializer, CitySerializer, AccommodationListSerializer,
    AccommodationDetailSerializer, AccommodationCreateSerializer,
    AccommodationImageSerializer, ReviewSerializer, AmenitySerializer
)

class UniversityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'city']


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'country']


class AccommodationViewSet(viewsets.ModelViewSet):
    queryset = Accommodation.objects.filter(is_approved=True)
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'description', 'address']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AccommodationListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return AccommodationCreateSerializer
        return AccommodationDetailSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by accommodation type
        acc_type = self.request.query_params.get('type', None)
        if acc_type:
            queryset = queryset.filter(accommodation_type=acc_type)
        
        # Filter by university
        university_id = self.request.query_params.get('university', None)
        if university_id:
            queryset = queryset.filter(university_id=university_id)
        
        # Filter by city
        city_id = self.request.query_params.get('city', None)
        if city_id:
            queryset = queryset.filter(city_id=city_id)
        
        # Filter by gender type
        gender = self.request.query_params.get('gender', None)
        if gender:
            queryset = queryset.filter(Q(gender_type=gender) | Q(gender_type='all'))
        
        # Filter by room type
        room_type = self.request.query_params.get('room_type', None)
        if room_type:
            queryset = queryset.filter(room_type=room_type)
        
        # Filter by overnight
        overnight = self.request.query_params.get('overnight', None)
        if overnight is not None:
            queryset = queryset.filter(overnight_allowed=overnight.lower() == 'true')
        
        return queryset
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def access_contact(self, request, pk=None):
        """Check and provide contact details after verifying admin fee payment"""
        accommodation = self.get_object()
        user = request.user
        
        # Check if user has paid admin fee for this university
        if not user.admin_fee_paid or user.admin_fee_university != accommodation.university:
            return Response({
                'error': 'Admin fee payment required',
                'message': 'Landlord contact details are accessible after admin fee payment',
                'university': accommodation.university.name if accommodation.university else None,
                'admin_fee_per_head': str(accommodation.university.admin_fee_per_head) if accommodation.university else None
            }, status=status.HTTP_402_PAYMENT_REQUIRED)
        
        if user.admin_fee_valid_for <= 0:
            return Response({
                'error': 'Admin fee expired',
                'message': 'Your admin fee allowance has been exhausted. Please make another payment.'
            }, status=status.HTTP_402_PAYMENT_REQUIRED)
        
        # Decrement valid_for count
        user.admin_fee_valid_for -= 1
        user.save()
        
        return Response({
            'house_number': accommodation.house_number,
            'landlord_phone': accommodation.landlord_phone,
            'caretaker_phone': accommodation.caretaker_phone,
            'latitude': str(accommodation.latitude) if accommodation.latitude else None,
            'longitude': str(accommodation.longitude) if accommodation.longitude else None,
            'remaining_contacts': user.admin_fee_valid_for
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_properties(self, request):
        """Get properties uploaded by the current landlord"""
        if request.user.user_type != 'landlord':
            return Response({'error': 'Only landlords can access this endpoint'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        properties = Accommodation.objects.filter(landlord=request.user)
        serializer = AccommodationListSerializer(properties, many=True)
        return Response(serializer.data)


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def get_queryset(self):
        queryset = super().get_queryset()
        accommodation_id = self.request.query_params.get('accommodation', None)
        if accommodation_id:
            queryset = queryset.filter(accommodation_id=accommodation_id)
        return queryset


class AccommodationImageViewSet(viewsets.ModelViewSet):
    queryset = AccommodationImage.objects.all()
    serializer_class = AccommodationImageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # Landlords can only see their own property images
        if self.request.user.user_type == 'landlord':
            queryset = queryset.filter(accommodation__landlord=self.request.user)
        return queryset
