"""MVT URL patterns for appointments app."""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.AppointmentListView.as_view(), name='appointment_list'),
    path('book/<int:doctor_pk>/', views.BookAppointmentView.as_view(), name='book_appointment'),
    path('<int:pk>/', views.AppointmentDetailView.as_view(), name='appointment_detail'),
    path('<int:pk>/cancel/', views.CancelAppointmentView.as_view(), name='cancel_appointment'),
    path('<int:pk>/confirm/', views.ConfirmAppointmentView.as_view(), name='confirm_appointment'),
    path('<int:pk>/complete/', views.CompleteAppointmentView.as_view(), name='complete_appointment'),
]
