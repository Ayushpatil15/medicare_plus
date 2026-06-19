"""DRF serializers for doctors app."""
from rest_framework import serializers
from .models import Doctor, Schedule


class ScheduleSerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = Schedule
        fields = ['id', 'day_of_week', 'day_name', 'start_time', 'end_time', 'is_active']


class DoctorSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    schedules = ScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Doctor
        fields = [
            'id', 'full_name', 'email', 'specialization', 'qualification',
            'experience_years', 'consultation_fee', 'bio', 'rating',
            'is_available', 'schedules',
        ]


class DoctorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing doctors."""
    full_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = Doctor
        fields = [
            'id', 'full_name', 'specialization', 'qualification',
            'experience_years', 'consultation_fee', 'rating', 'is_available',
        ]
