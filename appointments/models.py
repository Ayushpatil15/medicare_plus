"""Appointment model with double-booking prevention."""
from django.db import models
from django.core.exceptions import ValidationError
from accounts.models import CustomUser
from doctors.models import Doctor


class Appointment(models.Model):
    """
    Represents a patient's booking with a doctor.
    Double-booking is prevented at both model (unique_together) and view level.
    """
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    patient = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='patient_appointments',
        limit_choices_to={'role': 'patient'},
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='doctor_appointments',
    )
    date = models.DateField()
    time_slot = models.TimeField()
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    reason = models.TextField(help_text='Reason for the appointment / symptoms')
    notes = models.TextField(blank=True, default='', help_text='Internal doctor notes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # DB-level double-booking guard
        unique_together = ('doctor', 'date', 'time_slot')
        ordering = ['-date', '-time_slot']

    def __str__(self):
        return (
            f"Appt #{self.pk} — {self.patient.full_name} with "
            f"Dr. {self.doctor.user.full_name} on {self.date} at {self.time_slot}"
        )

    def clean(self):
        """Additional validation: appointment must be in the future."""
        import datetime
        if self.date and self.date < datetime.date.today():
            raise ValidationError('Appointment date cannot be in the past.')

    @property
    def is_cancellable(self):
        return self.status in (self.STATUS_PENDING, self.STATUS_CONFIRMED)

    @property
    def has_prescription(self):
        return hasattr(self, 'prescription')

    @property
    def status_badge_class(self):
        return {
            self.STATUS_PENDING: 'warning',
            self.STATUS_CONFIRMED: 'info',
            self.STATUS_COMPLETED: 'success',
            self.STATUS_CANCELLED: 'danger',
        }.get(self.status, 'secondary')
