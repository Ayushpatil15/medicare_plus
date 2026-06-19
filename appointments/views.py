"""MVT views for appointments app."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views import View
from django.views.generic import ListView, DetailView
from django.core.exceptions import PermissionDenied
from .models import Appointment
from .forms import BookAppointmentForm, AppointmentNotesForm
from doctors.models import Doctor


class AppointmentListView(LoginRequiredMixin, ListView):
    """List appointments scoped to the current user's role."""
    model = Appointment
    template_name = 'appointments/history.html'
    context_object_name = 'appointments'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related('patient', 'doctor__user')
        if user.is_patient:
            qs = qs.filter(patient=user)
        elif user.is_doctor:
            qs = qs.filter(doctor__user=user)
        else:  # admin
            pass  # sees everything
        status_filter = self.request.GET.get('status', '')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Appointment.STATUS_CHOICES
        context['current_status'] = self.request.GET.get('status', '')
        return context


class BookAppointmentView(LoginRequiredMixin, View):
    """Patient books an appointment with a doctor."""
    template_name = 'appointments/doctor_detail.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_patient:
            raise PermissionDenied('Only patients can book appointments.')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, doctor_pk):
        doctor = get_object_or_404(Doctor, pk=doctor_pk, is_available=True)
        form = BookAppointmentForm(doctor=doctor)
        reviews = doctor.reviews.select_related('patient').order_by('-created_at')[:10]
        return render(request, self.template_name, {
            'form': form,
            'doctor': doctor,
            'reviews': reviews
        })

    def post(self, request, doctor_pk):
        doctor = get_object_or_404(Doctor, pk=doctor_pk, is_available=True)
        form = BookAppointmentForm(request.POST, doctor=doctor)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.doctor = doctor
            appointment.status = Appointment.STATUS_PENDING
            appointment.save()
            messages.success(
                request,
                f'Appointment booked with Dr. {doctor.user.full_name} on '
                f'{appointment.date} at {appointment.time_slot.strftime("%H:%M")}. '
                f'Awaiting confirmation.'
            )
            return redirect('appointment_detail', pk=appointment.pk)
        reviews = doctor.reviews.select_related('patient').order_by('-created_at')[:10]
        return render(request, self.template_name, {
            'form': form,
            'doctor': doctor,
            'reviews': reviews
        })


class AppointmentDetailView(LoginRequiredMixin, View):
    """Appointment detail with role-appropriate actions."""
    template_name = 'appointments/appointment_detail.html'

    def _get_appointment(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        user = request.user
        if user.is_patient and appt.patient != user:
            raise PermissionDenied
        if user.is_doctor and appt.doctor.user != user:
            raise PermissionDenied
        return appt

    def get(self, request, pk):
        appt = self._get_appointment(request, pk)
        notes_form = AppointmentNotesForm(instance=appt) if request.user.is_doctor else None
        return render(request, self.template_name, {
            'appointment': appt,
            'notes_form': notes_form,
        })

    def post(self, request, pk):
        appt = self._get_appointment(request, pk)
        if request.user.is_doctor:
            notes_form = AppointmentNotesForm(request.POST, instance=appt)
            if notes_form.is_valid():
                notes_form.save()
                messages.success(request, 'Notes saved.')
        return redirect('appointment_detail', pk=pk)


class CancelAppointmentView(LoginRequiredMixin, View):
    """Cancel an appointment (patient or doctor)."""

    def post(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        user = request.user
        if user.is_patient and appt.patient != user:
            raise PermissionDenied
        if user.is_doctor and appt.doctor.user != user:
            raise PermissionDenied
        if not appt.is_cancellable:
            messages.error(request, 'This appointment cannot be cancelled.')
            return redirect('appointment_detail', pk=pk)
        appt.status = Appointment.STATUS_CANCELLED
        appt.save()
        messages.warning(request, 'Appointment has been cancelled.')
        return redirect('appointment_list')


class ConfirmAppointmentView(LoginRequiredMixin, View):
    """Doctor confirms a pending appointment."""

    def post(self, request, pk):
        if not request.user.is_doctor:
            raise PermissionDenied
        appt = get_object_or_404(Appointment, pk=pk, doctor__user=request.user)
        if appt.status == Appointment.STATUS_PENDING:
            appt.status = Appointment.STATUS_CONFIRMED
            appt.save()
            messages.success(request, 'Appointment confirmed.')
        else:
            messages.error(request, 'Only pending appointments can be confirmed.')
        return redirect('appointment_detail', pk=pk)


class CompleteAppointmentView(LoginRequiredMixin, View):
    """Doctor marks an appointment as completed."""

    def post(self, request, pk):
        if not request.user.is_doctor:
            raise PermissionDenied
        appt = get_object_or_404(Appointment, pk=pk, doctor__user=request.user)
        if appt.status == Appointment.STATUS_CONFIRMED:
            appt.status = Appointment.STATUS_COMPLETED
            appt.save()
            messages.success(request, 'Appointment marked as completed.')
        else:
            messages.error(request, 'Only confirmed appointments can be marked completed.')
        return redirect('appointment_detail', pk=pk)
