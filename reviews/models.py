"""Review model — patients rate doctors after completed appointments."""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from accounts.models import CustomUser
from doctors.models import Doctor


class Review(models.Model):
    """One review per patient per doctor, only after a completed appointment."""
    patient = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='reviews_given',
        limit_choices_to={'role': 'patient'},
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='reviews',
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('patient', 'doctor')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.patient.full_name} → Dr. {self.doctor.user.full_name}: {self.rating}★"

    def get_stars_range(self):
        """Return list for template star rendering."""
        return range(1, 6)


@receiver(post_save, sender=Review)
def update_doctor_rating_on_save(sender, instance, **kwargs):
    instance.doctor.update_rating()


@receiver(post_delete, sender=Review)
def update_doctor_rating_on_delete(sender, instance, **kwargs):
    instance.doctor.update_rating()
