from django.db import models

class Car(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('MAINTENANCE', 'Maintenance'),
        ('RETIRED', 'Retired'),
    ]

    make = models.CharField(max_length=100)        # e.g., Toyota
    model = models.CharField(max_length=100)       # e.g., Corolla
    year = models.PositiveIntegerField()
    registration_number = models.CharField(max_length=50, unique=True)
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    seats = models.PositiveSmallIntegerField(default=4)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.make} {self.model} ({self.registration_number})"


class Customer(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    driver_license = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name or ''}".strip()


class Booking(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    ]

    car = models.ForeignKey(Car, on_delete=models.PROTECT, related_name='bookings')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='bookings')
    start_date = models.DateField()
    end_date = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking {self.pk} - {self.car} for {self.customer}"

    def calculate_total(self):
        days = (self.end_date - self.start_date).days + 1
        return self.car.daily_rate * days