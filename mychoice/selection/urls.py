from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from django.urls import path
from selection.views.UserViews import SignupAPIView, LoginAPIView, EventAPIView, SeatListingAPIView, BookTicketsAPIView, PaymentConfirmationAPIView


urlpatterns = [
    path('signup/', SignupAPIView.as_view(), name='signup'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('event/', EventAPIView.as_view(), name='events'),
    path('seats/', SeatListingAPIView.as_view(), name='seats'),
    path('seat-locked/', BookTicketsAPIView.as_view(), name='seat-reserved'),
    path('payment-done/', PaymentConfirmationAPIView.as_view(), name='payment-done')
]