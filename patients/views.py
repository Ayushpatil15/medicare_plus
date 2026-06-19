from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.utils import timezone
from appointments.models import Appointment
from prescriptions.models import Prescription

class PatientDashboardView(LoginRequiredMixin, View):
    template_name = 'patients/dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_patient:
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        user = request.user
        appointments = Appointment.objects.filter(patient=user).select_related(
            'doctor__user'
        ).order_by('-date', 'time_slot')

        upcoming_appointments = appointments.filter(
            status__in=['pending', 'confirmed'],
            date__gte=timezone.now().date(),
        )

        active_prescriptions_count = Prescription.objects.filter(
            appointment__patient=user
        ).count()

        context = {
            'upcoming_count': upcoming_appointments.count(),
            'upcoming_appointments': upcoming_appointments[:5],
            'recent_appointments': appointments[:5],
            'active_prescriptions_count': active_prescriptions_count,
            'health_index': 92, # mock value matching layout
        }
        return render(request, self.template_name, context)
