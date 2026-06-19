"""REST API URL patterns for appointments app."""
from django.urls import path
from . import api_views

urlpatterns = [
    path('appointments/', api_views.AppointmentListCreateAPIView.as_view(), name='api_appointment_list'),
    path('appointments/<int:pk>/', api_views.AppointmentRetrieveUpdateAPIView.as_view(), name='api_appointment_detail'),
    path('appointments/<int:pk>/cancel/', api_views.AppointmentCancelAPIView.as_view(), name='api_appointment_cancel'),
]
