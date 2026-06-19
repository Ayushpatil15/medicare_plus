"""Admin registration for prescriptions app."""
from django.contrib import admin
from .models import Prescription


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_patient', 'get_doctor', 'get_appointment_date', 'created_at')
    search_fields = (
        'appointment__patient__username',
        'appointment__doctor__user__first_name',
        'appointment__doctor__user__last_name',
    )
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)

    @admin.display(description='Patient')
    def get_patient(self, obj):
        return obj.appointment.patient.full_name

    @admin.display(description='Doctor')
    def get_doctor(self, obj):
        return f"Dr. {obj.appointment.doctor.user.full_name}"

    @admin.display(description='Appointment Date')
    def get_appointment_date(self, obj):
        return obj.appointment.date
