"""URL patterns for reviews app."""
from django.urls import path
from . import views

urlpatterns = [
    path('doctor/<int:doctor_pk>/', views.ReviewListView.as_view(), name='review_list'),
    path('create/<int:doctor_pk>/', views.ReviewCreateView.as_view(), name='review_create'),
]
