from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UniversityViewSet, CityViewSet, AccommodationViewSet,
    ReviewViewSet, AccommodationImageViewSet
)

router = DefaultRouter()
router.register(r'universities', UniversityViewSet)
router.register(r'cities', CityViewSet)
router.register(r'accommodations', AccommodationViewSet)
router.register(r'reviews', ReviewViewSet)
router.register(r'images', AccommodationImageViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
