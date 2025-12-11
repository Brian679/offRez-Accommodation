from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accommodations.models import University, City, Accommodation, Amenity
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Populating database...')
        
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@offrez.com',
                password='admin123',
                user_type='general'
            )
            self.stdout.write(self.style.SUCCESS('Created admin user (username: admin, password: admin123)'))
        
        # Create landlord
        if not User.objects.filter(username='landlord1').exists():
            landlord = User.objects.create_user(
                username='landlord1',
                email='landlord@offrez.com',
                password='landlord123',
                user_type='landlord',
                phone_number='0771234567'
            )
            self.stdout.write(self.style.SUCCESS('Created landlord user (username: landlord1, password: landlord123)'))
        else:
            landlord = User.objects.get(username='landlord1')
        
        # Create cities
        cities_data = [
            {'name': 'Harare', 'country': 'Zimbabwe'},
            {'name': 'Bulawayo', 'country': 'Zimbabwe'},
            {'name': 'Gweru', 'country': 'Zimbabwe'},
            {'name': 'Mutare', 'country': 'Zimbabwe'},
        ]
        
        for city_data in cities_data:
            city, created = City.objects.get_or_create(**city_data)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created city: {city.name}'))
        
        # Create universities
        universities_data = [
            {'name': 'University of Zimbabwe', 'city': 'Harare', 'admin_fee_per_head': Decimal('50.00')},
            {'name': 'Midlands State University', 'city': 'Gweru', 'admin_fee_per_head': Decimal('40.00')},
            {'name': 'National University of Science and Technology', 'city': 'Bulawayo', 'admin_fee_per_head': Decimal('45.00')},
            {'name': 'Africa University', 'city': 'Mutare', 'admin_fee_per_head': Decimal('55.00')},
        ]
        
        for uni_data in universities_data:
            uni, created = University.objects.get_or_create(**uni_data)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created university: {uni.name}'))
        
        # Create amenities
        amenities_data = ['WiFi', 'Parking', 'Security', 'Water', 'Electricity', 'Kitchen', 'Laundry', 'Study Room']
        
        for amenity_name in amenities_data:
            amenity, created = Amenity.objects.get_or_create(name=amenity_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created amenity: {amenity_name}'))
        
        # Create sample accommodations
        uz = University.objects.get(name='University of Zimbabwe')
        harare = City.objects.get(name='Harare')
        
        accommodations_data = [
            {
                'title': 'Modern Student Apartment - Mt Pleasant',
                'description': 'Fully furnished apartment close to UZ campus with all amenities',
                'accommodation_type': 'student',
                'landlord': landlord,
                'university': uz,
                'city': harare,
                'address': '123 Mt Pleasant Drive, Harare',
                'distance_to_campus': Decimal('2.5'),
                'price': Decimal('250.00'),
                'gender_type': 'all',
                'room_type': 'sharing2',
                'overnight_allowed': True,
                'available_spaces': 4,
                'house_number': 'House 123',
                'landlord_phone': '0771234567',
                'caretaker_phone': '0779876543',
                'is_approved': True,
            },
            {
                'title': 'Girls Only Residence - Avondale',
                'description': 'Safe and secure accommodation for female students',
                'accommodation_type': 'student',
                'landlord': landlord,
                'university': uz,
                'city': harare,
                'address': '456 Avondale Road, Harare',
                'distance_to_campus': Decimal('3.0'),
                'price': Decimal('300.00'),
                'gender_type': 'girls',
                'room_type': 'single',
                'overnight_allowed': False,
                'available_spaces': 2,
                'house_number': 'House 456',
                'landlord_phone': '0771234567',
                'caretaker_phone': '0779876543',
                'is_approved': True,
            },
            {
                'title': 'Budget Friendly Rooms - Belvedere',
                'description': 'Affordable rooms for students on a budget',
                'accommodation_type': 'student',
                'landlord': landlord,
                'university': uz,
                'city': harare,
                'address': '789 Belvedere Street, Harare',
                'distance_to_campus': Decimal('4.5'),
                'price': Decimal('150.00'),
                'gender_type': 'boys',
                'room_type': 'sharing4',
                'overnight_allowed': True,
                'available_spaces': 8,
                'house_number': 'House 789',
                'landlord_phone': '0771234567',
                'caretaker_phone': '',
                'is_approved': True,
            },
        ]
        
        for acc_data in accommodations_data:
            acc, created = Accommodation.objects.get_or_create(
                title=acc_data['title'],
                defaults=acc_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created accommodation: {acc.title}'))
        
        self.stdout.write(self.style.SUCCESS('Database populated successfully!'))
        self.stdout.write(self.style.WARNING('\nLogin credentials:'))
        self.stdout.write('Admin: username=admin, password=admin123')
        self.stdout.write('Landlord: username=landlord1, password=landlord123')
