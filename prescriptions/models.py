"""Prescription model — one per completed appointment, doctor-created only."""
from django.db import models
from appointments.models import Appointment


class Prescription(models.Model):
    """Linked to a completed appointment. Only the treating doctor can create/edit."""
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name='prescription',
    )
    medicines = models.TextField(
        help_text='List medicines, dosage, and frequency (one per line).'
    )
    notes = models.TextField(
        blank=True,
        default='',
        help_text='Additional clinical notes, dietary advice, follow-up instructions.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Prescription for {self.appointment}"

    @property
    def doctor(self):
        return self.appointment.doctor

    @property
    def patient(self):
        return self.appointment.patient
