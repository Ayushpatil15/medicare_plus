"""Core app views — home page and role-based dashboards."""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.utils import timezone
from datetime import timedelta
import json


class HomeView(View):
    """Landing page — redirect authenticated users to their dashboard."""
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        from doctors.models import Doctor
        doctors = Doctor.objects.filter(is_available=True).select_related('user')[:4]
        features = [
            {'icon': '📅', 'title': 'Easy Booking', 'desc': 'Book appointments in under 60 seconds with real-time slot availability.'},
            {'icon': '👨‍⚕️', 'title': 'Top Specialists', 'desc': 'Access verified doctors across 15+ specializations.'},
            {'icon': '💊', 'title': 'Digital Prescriptions', 'desc': 'Receive and store prescriptions digitally after every consultation.'},
            {'icon': '⭐', 'title': 'Verified Reviews', 'desc': 'Read honest patient reviews to choose the right doctor.'},
        ]
        return render(request, 'home.html', {'features': features, 'doctors': doctors})


@login_required
def dashboard_redirect(request):
    """Redirect to the correct dashboard based on role."""
    if request.user.is_patient:
        return redirect('patient_dashboard')
    elif request.user.is_doctor:
        return redirect('doctor_dashboard')
    else:  # admin or staff
        return redirect('admin_dashboard')
