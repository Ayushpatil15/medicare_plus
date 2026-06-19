"""DRF serializers for appointments app."""
from rest_framework import serializers
from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.user.full_name', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.specialization', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name',
            'doctor_specialization', 'date', 'time_slot', 'status',
            'status_display', 'reason', 'notes', 'created_at',
        ]
        read_only_fields = ['patient', 'status', 'created_at']

    def validate(self, data):
        doctor = data.get('doctor')
        date = data.get('date')
        time_slot = data.get('time_slot')
        import datetime
        if date and date < datetime.date.today():
            raise serializers.ValidationError('Appointment date cannot be in the past.')
        if doctor and date and time_slot:
            conflict = Appointment.objects.filter(
                doctor=doctor, date=date, time_slot=time_slot
            ).exclude(status='cancelled')
            if self.instance:
                conflict = conflict.exclude(pk=self.instance.pk)
            if conflict.exists():
                raise serializers.ValidationError('This time slot is already booked.')
        return data

    def create(self, validated_data):
        validated_data['patient'] = self.context['request'].user
        return super().create(validated_data)
