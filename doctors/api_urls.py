"""REST API URL patterns for doctors app."""
from django.urls import path
from . import api_views

urlpatterns = [
    path('doctors/', api_views.DoctorListAPIView.as_view(), name='api_doctor_list'),
    path('doctors/<int:pk>/', api_views.DoctorDetailAPIView.as_view(), name='api_doctor_detail'),
    path('doctors/<int:pk>/schedules/', api_views.DoctorScheduleAPIView.as_view(), name='api_doctor_schedules'),
    path('doctors/<int:pk>/slots/', api_views.DoctorAvailableSlotsAPIView.as_view(), name='api_doctor_slots'),
]
