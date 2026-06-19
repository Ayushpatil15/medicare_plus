"""URL patterns for core app."""
from django.urls import path
from . import views
from patients.views import PatientDashboardView
from doctors.views import DoctorDashboardView
from adminpanel.views import AdminDashboardView

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    path('dashboard/patient/', PatientDashboardView.as_view(), name='patient_dashboard'),
    path('dashboard/doctor/', DoctorDashboardView.as_view(), name='doctor_dashboard'),
    path('dashboard/admin/', AdminDashboardView.as_view(), name='admin_dashboard'),
]
