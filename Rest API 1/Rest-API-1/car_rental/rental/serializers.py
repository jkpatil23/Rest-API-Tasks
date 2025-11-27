from rest_framework import serializers
from django.db.models import Q
from .models import Car, Customer, Booking

class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = '__all__'


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)

    class Meta:
        model = Booking
        fields = ['id', 'car', 'customer', 'start_date', 'end_date', 'total_price', 'status', 'created_at']
        read_only_fields = ['created_at', 'total_price']

    def validate(self, data):
        """
        Validate dates and availability:
         - start_date <= end_date
         - car must be ACTIVE
         - no overlapping CONFIRMED bookings for same car
        """
        car = data.get('car') or getattr(self.instance, 'car', None)
        start_date = data.get('start_date') or getattr(self.instance, 'start_date', None)
        end_date = data.get('end_date') or getattr(self.instance, 'end_date', None)
        status = data.get('status') or getattr(self.instance, 'status', None)

        if not car or not start_date or not end_date:
            raise serializers.ValidationError("car, start_date and end_date are required.")

        if start_date > end_date:
            raise serializers.ValidationError("start_date cannot be after end_date.")

        if car.status != 'ACTIVE':
            raise serializers.ValidationError("Car is not available for booking (not ACTIVE).")

        # Check overlapping CONFIRMED bookings (exclude current instance when updating)
        overlapping_qs = Booking.objects.filter(
            car=car,
            status='CONFIRMED'
        ).exclude(
            Q(end_date__lt=start_date) | Q(start_date__gt=end_date)
        )
        if self.instance:
            overlapping_qs = overlapping_qs.exclude(pk=self.instance.pk)

        if overlapping_qs.exists():
            raise serializers.ValidationError("Car is already booked for the selected dates.")

        return data

    def create(self, validated_data):
        # compute total_price using car.daily_rate * days
        booking = Booking(**validated_data)
        booking.total_price = booking.calculate_total()
        booking.save()
        # Optionally set car status? We'll leave car.status unchanged (cars remain ACTIVE)
        return booking

    def update(self, instance, validated_data):
        # update instance fields, recalc total
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.total_price = instance.calculate_total()
        instance.save()
        return instance