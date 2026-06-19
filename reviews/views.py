"""Views for reviews app."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views import View
from django.views.generic import ListView
from .models import Review
from .forms import ReviewForm
from doctors.models import Doctor
from appointments.models import Appointment


class ReviewListView(LoginRequiredMixin, ListView):
    """Public list of reviews for a specific doctor."""
    model = Review
    template_name = 'reviews/review_list.html'
    context_object_name = 'reviews'
    paginate_by = 10

    def get_queryset(self):
        self.doctor = get_object_or_404(Doctor, pk=self.kwargs['doctor_pk'])
        return Review.objects.filter(doctor=self.doctor).select_related('patient')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['doctor'] = self.doctor
        return context


class ReviewCreateView(LoginRequiredMixin, View):
    """Patient creates a review for a doctor (must have completed appointment)."""
    template_name = 'reviews/review_form.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_patient:
            raise PermissionDenied('Only patients can submit reviews.')
        return super().dispatch(request, *args, **kwargs)

    def _check_eligibility(self, request, doctor):
        """Patient must have a completed appointment with this doctor."""
        if not Appointment.objects.filter(
            patient=request.user, doctor=doctor, status='completed'
        ).exists():
            messages.error(request, 'You can only review doctors after a completed appointment.')
            return False
        if Review.objects.filter(patient=request.user, doctor=doctor).exists():
            messages.info(request, 'You have already reviewed this doctor.')
            return False
        return True

    def get(self, request, doctor_pk):
        doctor = get_object_or_404(Doctor, pk=doctor_pk)
        if not self._check_eligibility(request, doctor):
            return redirect('doctor_detail', pk=doctor_pk)
        form = ReviewForm()
        return render(request, self.template_name, {'form': form, 'doctor': doctor})

    def post(self, request, doctor_pk):
        doctor = get_object_or_404(Doctor, pk=doctor_pk)
        if not self._check_eligibility(request, doctor):
            return redirect('doctor_detail', pk=doctor_pk)
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.patient = request.user
            review.doctor = doctor
            review.save()
            messages.success(request, 'Thank you for your review!')
            return redirect('doctor_detail', pk=doctor_pk)
        return render(request, self.template_name, {'form': form, 'doctor': doctor})
