from rest_framework.generics import CreateAPIView, ListAPIView
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken


from selection.serializers.UserSerializer import SignupSerializer, LoginSerializer, BookTicketSerializer, EventSerializer, PaymentConfirmationSerializer, BookingResponseSerializer, SeatsListingSerializer
from selection.models import Event, Seat, User, Booking
from selection.filters.seat_filters import SeatFilters
from selection.services.expired_time import release_expired_bookings

from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend



class SignupAPIView(CreateAPIView):
    serializer_class = SignupSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)

            data = {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "email": user.email,
            }

            return Response({"status": "success", "message" : "Successfully Login.","data": data}, status=status.HTTP_200_OK)

        return Response({"status": "Error", "message" : "Validation errors.","errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(CreateAPIView):
    serializer_class = LoginSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.serializer_class(data = request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            refresh = RefreshToken.for_user(user)
            data = {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "email": user.email,
            }
            return Response({"status": "success", "message" : "Successfully Login.","data": data}, status=status.HTTP_200_OK)

        return Response({"status": "Error", "message" : "Validation errors.","errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class BookTicketsAPIView(CreateAPIView):
    serializer_class = BookTicketSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.serializer_class(data = request.data, context = {"request":request})
        serializer.is_valid(raise_exception=True)
        bookings = serializer.save()

        response_serializer = BookingResponseSerializer(bookings)

        return Response({"status": "success", "message" : "Successfully Login.","data": response_serializer.data}, status=status.HTTP_200_OK)



class EventAPIView(ListAPIView):
    queryset = Event.objects.all().exclude(timings__lte = timezone.now())
    serializer_class = EventSerializer


class SeatListingAPIView(ListAPIView):
    queryset = Seat.objects.all()
    serializer_class = SeatsListingSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = SeatFilters

    def get_queryset(self):
        release_expired_bookings()
        return super().get_queryset()


class PaymentConfirmationAPIView(CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = PaymentConfirmationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data = request.data)
        if serializer.is_valid():
            booking = serializer.save()
            return Response({
                "status":"success",
                "message": "Purchased successfully",
                "data":"QWERTY"
            }, status = status.HTTP_200_OK)
        return Response({"status":"error", "message":"Validation Error", "error":serializer.errors}, status = status.HTTP_400_BAD_REQUEST)