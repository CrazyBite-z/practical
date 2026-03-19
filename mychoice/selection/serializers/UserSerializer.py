from rest_framework import serializers
from selection.models import User, Booking, Event, Seat
from django.shortcuts import get_object_or_404
from django.contrib.auth.hashers import check_password
from django.utils import timezone
from django.db import transaction
from datetime import timedelta



class SignupSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ('email', 'password',)

    def validate(self, attrs):
        email = attrs["email"]
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email":"User with this email already exists."})

        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user



class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):

        email = attrs['email']
        user = User.objects.filter(email = email).first()
        if not user:
            raise serializers.ValidationError({"email":"User with email address does not exist"})

        if not check_password(attrs['password'], user.password):
            raise serializers.ValidationError({"password":"Email or password is incorrect."})
        return user


class BookTicketSerializer(serializers.ModelSerializer):
    seat = serializers.ListField(child =serializers.IntegerField())

    class Meta:
        model = Booking
        fields = ('seat',)

    def validate(self, attrs):
        seat_id = attrs['seat']
        seats = Seat.objects.filter(id__in= seat_id)

        events = seats.values_list('event', flat=True).distinct()
        if events.count() > 1:
            raise serializers.ValidationError("Seats must belong to same event")

        return attrs

    def create(self, validated_data):
        user = self.context['request'].user
        seat_ids = validated_data['seat']

        with transaction.atomic():
            seats = Seat.objects.select_for_update().filter(id__in=seat_ids)

            if len(seat_ids) != seats.count():
                raise serializers.ValidationError({"seat":"There is no seat with this ID"})

            print(seats.exclude(status='pending'))
            if seats.exclude(status='pending').exists():
                raise serializers.ValidationError({"seat":"Few seats is reserved"})

            booking = Booking.objects.create(
                user=user,
                expired_at=timezone.now() + timedelta(minutes=10),
                transaction='pending'
            )

            booking.seat.set(seats)

            seats.update(status='requested')

        return booking

class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = ('id', 'name', 'timings',)


class SeatsListingSerializer(serializers.ModelSerializer):
    event_name = serializers.CharField(source = 'event.name')

    class Meta:
        model = Seat
        fields = ('id', 'event', 'event_name', 'numbers', 'status',)


class BookingResponseSerializer(serializers.ModelSerializer):
    seat = SeatsListingSerializer(many=True)

    class Meta:
        model = Booking
        fields = ('id', 'seat', 'expired_at', 'transaction',)


class PaymentConfirmationSerializer(serializers.Serializer):
    seats = serializers.ListField(child = serializers.IntegerField())
    booking = serializers.IntegerField(required=True)

    def validate(self, attrs):
        seat = attrs['seats']
        booking_id = attrs['booking']

        booking = Booking.objects.filter(id = booking_id).first()
        if not booking:
            raise serializers.ValidationError({"booking":"Their is no booking."})

        if booking.transaction == 'completed':
            raise serializers.ValidationError({"booking":"Booking for this seats are already done."})

        if booking.transaction == 'canceled':
            raise serializers.ValidationError({"booking":"Booking has been canceled."})

        if booking.expired_at < timezone.now():
            booking.transaction = "canceled"
            booking.save()
            booking.seat.update(status = 'pending')
            raise serializers.ValidationError({"Expired":"The given time limit is exceeded."})
        return attrs

    def create(self, validated_data):
        booking = validated_data['booking']
        booking = Booking.objects.filter(id = booking).first()
        booking.transaction= 'completed'
        booking.seat.update(status='purchased')
        booking.save()
        return booking