from django.utils import timezone
from selection.models import Booking, Seat

def release_expired_bookings():
    expired_bookings = Booking.objects.filter(
        transaction='pending',
        expired_at__lte=timezone.now()
    )

    for booking in expired_bookings:
        booking.transaction = 'canceled'
        booking.save()

        booking.seat.update(status='pending')