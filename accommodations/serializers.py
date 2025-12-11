from rest_framework import serializers
from .models import (
    University, City, Accommodation, AccommodationImage, 
    Review, Amenity, AccommodationAmenity
)

class UniversitySerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = '__all__'


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = '__all__'


class AccommodationImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccommodationImage
        fields = '__all__'


class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'accommodation', 'user', 'username', 'rating', 'comment', 'created_at', 'updated_at']
        read_only_fields = ['user']


class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = '__all__'


class AccommodationListSerializer(serializers.ModelSerializer):
    images = AccommodationImageSerializer(many=True, read_only=True)
    average_rating = serializers.ReadOnlyField()
    reviews_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Accommodation
        fields = [
            'id', 'title', 'description', 'accommodation_type', 'city', 'university',
            'price', 'gender_type', 'room_type', 'overnight_allowed', 'available_spaces',
            'distance_to_campus', 'images', 'average_rating', 'reviews_count', 'created_at'
        ]
    
    def get_reviews_count(self, obj):
        return obj.reviews.count()


class AccommodationDetailSerializer(serializers.ModelSerializer):
    images = AccommodationImageSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    average_rating = serializers.ReadOnlyField()
    landlord_username = serializers.CharField(source='landlord.username', read_only=True)
    amenities = serializers.SerializerMethodField()
    
    # Contact details - conditionally shown based on payment
    contact_details = serializers.SerializerMethodField()
    
    class Meta:
        model = Accommodation
        fields = [
            'id', 'title', 'description', 'accommodation_type', 'city', 'university',
            'address', 'latitude', 'longitude', 'distance_to_campus', 'price',
            'gender_type', 'room_type', 'overnight_allowed', 'available_spaces',
            'landlord_username', 'images', 'reviews', 'average_rating', 'amenities',
            'contact_details', 'created_at', 'updated_at'
        ]
    
    def get_amenities(self, obj):
        return [am.amenity.name for am in obj.amenities.all()]
    
    def get_contact_details(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            user = request.user
            # Check if user has paid admin fee for this university
            if (user.admin_fee_paid and 
                user.admin_fee_university == obj.university and 
                user.admin_fee_valid_for > 0):
                return {
                    'house_number': obj.house_number,
                    'landlord_phone': obj.landlord_phone,
                    'caretaker_phone': obj.caretaker_phone,
                    'latitude': str(obj.latitude) if obj.latitude else None,
                    'longitude': str(obj.longitude) if obj.longitude else None,
                }
        return None


class AccommodationCreateSerializer(serializers.ModelSerializer):
    images = AccommodationImageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Accommodation
        exclude = ['is_approved', 'landlord']
        
    def create(self, validated_data):
        validated_data['landlord'] = self.context['request'].user
        return super().create(validated_data)
