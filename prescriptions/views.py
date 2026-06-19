"""MVT views for prescriptions app."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views import View
from django.views.generic import ListView, DetailView
from .models import Prescription
from .forms import PrescriptionForm
from appointments.models import Appointment


class PrescriptionListView(LoginRequiredMixin, ListView):
    """List prescriptions scoped to the current user."""
    model = Prescription
    template_name = 'prescriptions/prescription_list.html'
    context_object_name = 'prescriptions'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        qs = Prescription.objects.select_related(
            'appointment__patient', 'appointment__doctor__user'
        )
        if user.is_patient:
            return qs.filter(appointment__patient=user)
        elif user.is_doctor:
            return qs.filter(appointment__doctor__user=user)
        return qs  # admin sees all


class PrescriptionDetailView(LoginRequiredMixin, View):
    """View a single prescription."""
    template_name = 'prescriptions/prescription_detail.html'

    def get(self, request, pk):
        prescription = get_object_or_404(Prescription, pk=pk)
        user = request.user
        if user.is_patient and prescription.patient != user:
            raise PermissionDenied
        if user.is_doctor and prescription.doctor.user != user:
            raise PermissionDenied
        return render(request, self.template_name, {'prescription': prescription})


class PrescriptionCreateView(LoginRequiredMixin, View):
    """Doctor creates prescription for a completed appointment."""
    template_name = 'prescriptions/prescription_form.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_doctor:
            raise PermissionDenied('Only doctors can create prescriptions.')
        return super().dispatch(request, *args, **kwargs)

    def _get_appointment(self, request, appointment_pk):
        appt = get_object_or_404(Appointment, pk=appointment_pk)
        if appt.doctor.user != request.user:
            raise PermissionDenied('This is not your appointment.')
        if appt.status != Appointment.STATUS_COMPLETED:
            messages.error(request, 'Prescription can only be added to completed appointments.')
            return None, appt
        if hasattr(appt, 'prescription'):
            messages.info(request, 'A prescription already exists. Editing it instead.')
            return None, appt
        return appt, None

    def get(self, request, appointment_pk):
        appt, error_appt = self._get_appointment(request, appointment_pk)
        if appt is None:
            if error_appt and hasattr(error_appt, 'prescription'):
                return redirect('prescription_edit', pk=error_appt.prescription.pk)
            return redirect('appointment_detail', pk=appointment_pk)
        form = PrescriptionForm()
        return render(request, self.template_name, {'form': form, 'appointment': appt})

    def post(self, request, appointment_pk):
        appt, _ = self._get_appointment(request, appointment_pk)
        if appt is None:
            return redirect('appointment_detail', pk=appointment_pk)
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.appointment = appt
            prescription.save()
            messages.success(request, 'Prescription created successfully.')
            return redirect('prescription_detail', pk=prescription.pk)
        return render(request, self.template_name, {'form': form, 'appointment': appt})


class PrescriptionEditView(LoginRequiredMixin, View):
    """Doctor edits an existing prescription."""
    template_name = 'prescriptions/prescription_form.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_doctor:
            raise PermissionDenied('Only doctors can edit prescriptions.')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, pk):
        prescription = get_object_or_404(Prescription, pk=pk)
        if prescription.doctor.user != request.user:
            raise PermissionDenied
        form = PrescriptionForm(instance=prescription)
        return render(request, self.template_name, {
            'form': form,
            'appointment': prescription.appointment,
            'editing': True,
        })

    def post(self, request, pk):
        prescription = get_object_or_404(Prescription, pk=pk)
        if prescription.doctor.user != request.user:
            raise PermissionDenied
        form = PrescriptionForm(request.POST, instance=prescription)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prescription updated successfully.')
            return redirect('prescription_detail', pk=pk)
        return render(request, self.template_name, {
            'form': form,
            'appointment': prescription.appointment,
            'editing': True,
        })
