"""Custom user model and profile for MediCare+."""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver


class CustomUser(AbstractUser):
    """
    Extends Django's AbstractUser with a role field.
    Inherits: username, email, first_name, last_name,
              password, is_staff, is_active, date_joined,
              groups, user_permissions — nothing removed.
    """
    ROLE_PATIENT = 'patient'
    ROLE_DOCTOR = 'doctor'
    ROLE_ADMIN = 'admin'

    ROLE_CHOICES = [
        (ROLE_PATIENT, 'Patient'),
        (ROLE_DOCTOR, 'Doctor'),
        (ROLE_ADMIN, 'Admin'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default=ROLE_PATIENT,
    )

    # Helper properties for clean template/view checks
    @property
    def is_patient(self):
        return self.role == self.ROLE_PATIENT

    @property
    def is_doctor(self):
        return self.role == self.ROLE_DOCTOR

    @property
    def is_admin_role(self):
        return self.role == self.ROLE_ADMIN

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"


class UserProfile(models.Model):
    """Extended profile info linked 1-to-1 with CustomUser."""
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.TextField(blank=True, default='')
    profile_pic = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
    )
    date_of_birth = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Profile of {self.user.full_name}"


@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    """Auto-create a UserProfile whenever a new CustomUser is saved."""
    if created:
        UserProfile.objects.get_or_create(user=instance)
