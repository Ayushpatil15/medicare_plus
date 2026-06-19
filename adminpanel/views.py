from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.utils import timezone
from datetime import timedelta
import json
from appointments.models import Appointment
from accounts.models import CustomUser
from doctors.models import Doctor

class AdminDashboardView(LoginRequiredMixin, View):
    template_name = 'adminpanel/dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not (request.user.is_admin_role or request.user.is_staff):
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        today = timezone.now().date()
        thirty_days_ago = today - timedelta(days=30)

        # Summary counts
        total_patients = CustomUser.objects.filter(role='patient').count()
        total_doctors = Doctor.objects.count()
        total_appointments = Appointment.objects.count()
        total_revenue = sum(
            a.doctor.consultation_fee
            for a in Appointment.objects.filter(status='completed').select_related('doctor')
        )

        # Bar chart: appointments per day (last 30 days)
        from django.db.models import Count
        appts_per_day = (
            Appointment.objects
            .filter(date__gte=thirty_days_ago)
            .values('date')
            .annotate(count=Count('id'))
            .order_by('date')
        )
        chart_days = [str(a['date']) for a in appts_per_day]
        chart_counts = [a['count'] for a in appts_per_day]

        # Doughnut chart: appointment status breakdown
        status_data = {
            label: Appointment.objects.filter(status=status).count()
            for status, label in Appointment.STATUS_CHOICES
        }

        context = {
            'total_patients': total_patients,
            'total_doctors': total_doctors,
            'total_appointments': total_appointments,
            'total_revenue': total_revenue,
            'today_appointments': Appointment.objects.filter(date=today).count(),
            'recent_appointments': Appointment.objects.select_related(
                'patient', 'doctor__user'
            ).order_by('-created_at')[:10],
            'recent_patients': CustomUser.objects.filter(role='patient').order_by('-date_joined')[:5],
            'chart_days': json.dumps(chart_days),
            'chart_counts': json.dumps(chart_counts),
            'status_labels': json.dumps(list(status_data.keys())),
            'status_values': json.dumps(list(status_data.values())),
        }
        return render(request, self.template_name, context)


class AdminStaffView(LoginRequiredMixin, View):
    template_name = 'adminpanel/staff.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not (request.user.is_admin_role or request.user.is_staff):
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        doctors = Doctor.objects.select_related('user').all()
        context = {
            'doctors': doctors,
            'total_staff': doctors.count() + 3, # mockup total padding
            'on_duty': doctors.filter(is_available=True).count(),
            'on_leave': 2,
            'open_shifts': 3,
        }
        return render(request, self.template_name, context)
