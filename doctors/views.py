"""MVT views for doctors app."""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from django.views import View
from .models import Doctor, Schedule


class DoctorListView(LoginRequiredMixin, ListView):
    """Browse all available doctors with optional specialization filter."""
    model = Doctor
    template_name = 'appointments/booking.html'
    context_object_name = 'doctors'
    paginate_by = 9

    def get_queryset(self):
        qs = Doctor.objects.filter(is_available=True).select_related('user')
        specialization = self.request.GET.get('specialization', '')
        search = self.request.GET.get('search', '')
        if specialization:
            qs = qs.filter(specialization=specialization)
        if search:
            qs = qs.filter(user__first_name__icontains=search) | \
                 qs.filter(user__last_name__icontains=search) | \
                 qs.filter(specialization__icontains=search)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['specializations'] = Doctor.SPECIALIZATIONS
        context['selected_spec'] = self.request.GET.get('specialization', '')
        context['search'] = self.request.GET.get('search', '')
        return context


class DoctorDetailView(LoginRequiredMixin, DetailView):
    """Doctor profile with schedule and reviews."""
    model = Doctor
    template_name = 'doctors/doctor_detail.html'
    context_object_name = 'doctor'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        doctor = self.object
        context['schedules'] = doctor.schedules.filter(is_active=True).order_by('day_of_week')
        context['reviews'] = doctor.reviews.select_related('patient').order_by('-created_at')[:10]
        context['can_review'] = False
        if self.request.user.is_patient:
            from appointments.models import Appointment
            # Patient can review if they have a completed appointment with this doctor
            context['can_review'] = Appointment.objects.filter(
                patient=self.request.user,
                doctor=doctor,
                status='completed',
            ).exists()
        return context


class DoctorDashboardView(LoginRequiredMixin, DetailView):
    """Doctor dashboard displaying schedule, metrics, and alerts."""
    template_name = 'doctors/schedule.html'

    def get(self, request, *args, **kwargs):
        from appointments.models import Appointment
        from django.utils import timezone
        
        try:
            doctor = request.user.doctor_profile
        except Doctor.DoesNotExist:
            return render(request, self.template_name, {'no_profile': True})

        appointments = Appointment.objects.filter(doctor=doctor).select_related('patient')
        today = timezone.now().date()

        todays_appointments = appointments.filter(date=today).order_by('time_slot')
        upcoming_appointments = appointments.filter(
            status__in=['pending', 'confirmed'],
            date__gte=today,
        ).order_by('date', 'time_slot')[:10]

        context = {
            'doctor': doctor,
            'total_appointments': appointments.count(),
            'pending_count': appointments.filter(status='pending').count(),
            'confirmed_count': appointments.filter(status='confirmed').count(),
            'completed_count': appointments.filter(status='completed').count(),
            'todays_appointments': todays_appointments,
            'upcoming_appointments': upcoming_appointments,
            'schedules': doctor.schedules.filter(is_active=True).order_by('day_of_week'),
            'total_slots': 12,
            'booked_slots': todays_appointments.count(),
            'open_slots': 12 - todays_appointments.count(),
        }
        return render(request, self.template_name, context)


class DoctorPatientRecordsView(LoginRequiredMixin, View):
    """View patient clinical records for this doctor."""
    template_name = 'doctors/patients.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_doctor:
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        from appointments.models import Appointment
        
        try:
            doctor = request.user.doctor_profile
        except Doctor.DoesNotExist:
            return render(request, self.template_name, {'no_profile': True})

        appointments = Appointment.objects.filter(doctor=doctor).select_related('patient')
        # Extract unique patients
        seen = set()
        patients_list = []
        for appt in appointments:
            if appt.patient.pk not in seen:
                seen.add(appt.patient.pk)
                patients_list.append(appt.patient)
        
        context = {
            'patients': patients_list,
            'doctor': doctor,
        }
        return render(request, self.template_name, context)
