"""URL patterns for prescriptions app."""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.PrescriptionListView.as_view(), name='prescription_list'),
    path('<int:pk>/', views.PrescriptionDetailView.as_view(), name='prescription_detail'),
    path('create/<int:appointment_pk>/', views.PrescriptionCreateView.as_view(), name='prescription_create'),
    path('edit/<int:pk>/', views.PrescriptionEditView.as_view(), name='prescription_edit'),
]
