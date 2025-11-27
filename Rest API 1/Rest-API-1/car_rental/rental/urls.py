from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import CarViewSet, CustomerViewSet, BookingViewSet

router = DefaultRouter()
router.register(r'cars', CarViewSet, basename='car')
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'bookings', BookingViewSet, basename='booking')

urlpatterns = [
    path('api/', include(router.urls)),
]