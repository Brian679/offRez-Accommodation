from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, register_user, login_user, logout_user, current_user

router = DefaultRouter()
router.register(r'users', UserViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('register/', register_user, name='register'),
    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
    path('current/', current_user, name='current_user'),
]
