"""URL patterns for accounts app."""
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.PatientRegisterView.as_view(), name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
]
