"""DRF serializers for prescriptions app."""
from rest_framework import serializers
from .models import Prescription


class PrescriptionSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='appointment.doctor.user.full_name', read_only=True)
    patient_name = serializers.CharField(source='appointment.patient.full_name', read_only=True)
    appointment_date = serializers.DateField(source='appointment.date', read_only=True)

    class Meta:
        model = Prescription
        fields = [
            'id', 'appointment', 'doctor_name', 'patient_name',
            'appointment_date', 'medicines', 'notes', 'created_at',
        ]
        read_only_fields = ['created_at']

    def validate_appointment(self, value):
        """Prescription only valid for completed appointments."""
        if value.status != 'completed':
            raise serializers.ValidationError(
                'Prescription can only be created for completed appointments.'
            )
        return value
