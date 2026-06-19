from django.urls import path
from .views import AdminStaffView

urlpatterns = [
    path('staff/', AdminStaffView.as_view(), name='admin_staff'),
]
