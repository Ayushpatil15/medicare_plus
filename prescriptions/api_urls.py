"""REST API URL patterns for prescriptions app."""
from django.urls import path
from . import api_views

urlpatterns = [
    path('prescriptions/', api_views.PrescriptionListCreateAPIView.as_view(), name='api_prescription_list'),
    path('prescriptions/<int:pk>/', api_views.PrescriptionRetrieveUpdateAPIView.as_view(), name='api_prescription_detail'),
]
