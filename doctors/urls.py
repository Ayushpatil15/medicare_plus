"""MVT URL patterns for doctors app."""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.DoctorListView.as_view(), name='doctor_list'),
    path('patients/', views.DoctorPatientRecordsView.as_view(), name='doctor_patients'),
    path('<int:pk>/', views.DoctorDetailView.as_view(), name='doctor_detail'),
]
