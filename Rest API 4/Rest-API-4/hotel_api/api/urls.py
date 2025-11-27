from django.urls import path
from .views import (
    UserListCreate, UserDetail,
    RoomListCreate, RoomDetail,
    BookingListCreate, BookingDetail,
)

urlpatterns = [
    # Users
    path('users/', UserListCreate.as_view(), name='user_list'),
    path('users/<int:pk>/', UserDetail.as_view(), name='user_detail'),

    # Rooms
    path('rooms/', RoomListCreate.as_view(), name='room_list'),
    path('rooms/<int:pk>/', RoomDetail.as_view(), name='room_detail'),

    # Bookings
    path('bookings/', BookingListCreate.as_view(), name='booking_list'),
    path('bookings/<int:pk>/', BookingDetail.as_view(), name='booking_detail'),
]