"""Models for doctors app — Doctor profile and weekly schedule."""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from accounts.models import CustomUser


class Doctor(models.Model):
    """Extended doctor profile linked to a CustomUser with role='doctor'."""
    SPECIALIZATIONS = [
        ('Cardiology', 'Cardiology'),
        ('Neurology', 'Neurology'),
        ('Pediatrics', 'Pediatrics'),
        ('Orthopedics', 'Orthopedics'),
        ('Dermatology', 'Dermatology'),
        ('Oncology', 'Oncology'),
        ('Psychiatry', 'Psychiatry'),
        ('Radiology', 'Radiology'),
        ('General Medicine', 'General Medicine'),
        ('Gynecology', 'Gynecology'),
        ('Ophthalmology', 'Ophthalmology'),
        ('ENT', 'ENT (Ear, Nose & Throat)'),
        ('Urology', 'Urology'),
        ('Endocrinology', 'Endocrinology'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='doctor_profile',
        limit_choices_to={'role': 'doctor'},
    )
    specialization = models.CharField(max_length=100, choices=SPECIALIZATIONS)
    qualification = models.CharField(max_length=200)
    experience_years = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    bio = models.TextField(blank=True, default='')
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('5'))],
    )
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating', 'user__first_name']

    def __str__(self):
        return f"Dr. {self.user.full_name} — {self.specialization}"

    def update_rating(self):
        """Recalculate average rating from all reviews."""
        from reviews.models import Review
        reviews = Review.objects.filter(doctor=self)
        if reviews.exists():
            avg = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg, 2)
        else:
            self.rating = 0.00
        self.save(update_fields=['rating'])


class Schedule(models.Model):
    """Doctor's availability for each day of the week."""
    DAYS = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.IntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('doctor', 'day_of_week')
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.doctor} — {self.get_day_of_week_display()} ({self.start_time}–{self.end_time})"

    def get_time_slots(self, interval_minutes=30):
        """Generate a list of time slot strings for this schedule."""
        from datetime import datetime, timedelta
        slots = []
        current = datetime.combine(datetime.today(), self.start_time)
        end = datetime.combine(datetime.today(), self.end_time)
        while current < end:
            slots.append(current.strftime('%H:%M'))
            current += timedelta(minutes=interval_minutes)
        return slots
