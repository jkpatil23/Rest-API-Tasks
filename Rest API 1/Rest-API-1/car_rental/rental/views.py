from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from datetime import datetime

from .models import Car, Customer, Booking
from .serializers import CarSerializer, CustomerSerializer, BookingSerializer

class CarViewSet(viewsets.ModelViewSet):
    queryset = Car.objects.all()
    serializer_class = CarSerializer

    @action(detail=False, methods=['get'])
    def available(self, request):
        """
        /api/cars/available/?start=YYYY-MM-DD&end=YYYY-MM-DD
        Returns cars that are ACTIVE and have no CONFIRMED booking overlapping the range.
        """
        start = request.GET.get('start')
        end = request.GET.get('end')
        if not start or not end:
            return Response({"detail": "Provide 'start' and 'end' query params (YYYY-MM-DD)."}, status=400)
        try:
            start_date = datetime.strptime(start, "%Y-%m-%d").date()
            end_date = datetime.strptime(end, "%Y-%m-%d").date()
        except ValueError:
            return Response({"detail": "Dates must be YYYY-MM-DD."}, status=400)
        # start <= end
        if start_date > end_date:
            return Response({"detail": "start cannot be after end."}, status=400)

        # Cars with overlapping CONFIRMED bookings:
        overlapping_booked_car_ids = Booking.objects.filter(
            status='CONFIRMED'
        ).exclude(
            Q(end_date__lt=start_date) | Q(start_date__gt=end_date)
        ).values_list('car_id', flat=True)

        available_cars = Car.objects.filter(status='ACTIVE').exclude(pk__in=list(overlapping_booked_car_ids))
        serializer = self.get_serializer(available_cars, many=True)
        return Response(serializer.data)


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer

    # Optionally add an action to confirm/cancel a booking
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        booking = self.get_object()
        # only allow confirm if not overlapping now
        # re-run serializer validation logic by partial update
        serializer = self.get_serializer(booking, data={'status': 'CONFIRMED'}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        booking = self.get_object()
        booking.status = 'CANCELLED'
        booking.save()
        return Response({'status': 'cancelled'})