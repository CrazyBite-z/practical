from django.contrib.auth.models import AbstractUser
from django.db import models
from utils.baseModel import BaseModel


class User(AbstractUser, BaseModel):
    username = None
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []


class Event(BaseModel):
    name = models.CharField(max_length=255, null=False)
    timings = models.DateTimeField()

    class Meta:
        db_table = 'events'


class SeatChoices(models.TextChoices):
    PENDING = 'pending', 'Pending'
    REQUESTED = 'requested', 'Requested'
    PURCHASED = 'purchased', 'Purchased'


class Seat(BaseModel):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='seats_event')
    numbers = models.CharField(max_length=255, null=False)
    status = models.CharField(max_length=10, choices = SeatChoices, default='pending')

    class Meta:
        db_table = 'seats'


class TransactionChoices(models.TextChoices):
    PENDING = 'pending', 'Pending'
    CANCELED = 'canceled', 'Canceled'
    COMPLETED = 'completed', 'Completed'


class Booking(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_booking')
    seat = models.ManyToManyField(Seat, related_name='seat_booking')
    expired_at = models.DateTimeField(null=True)
    transaction = models.CharField(max_length=10, choices=TransactionChoices, default='pending')

    class Meta:
        db_table = 'bookings'