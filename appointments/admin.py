"""Admin registration for appointments app."""
from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'doctor', 'date', 'time_slot', 'status', 'created_at')
    list_filter = ('status', 'date', 'doctor__specialization')
    search_fields = ('patient__username', 'patient__email', 'doctor__user__first_name',
                     'doctor__user__last_name')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25
    date_hierarchy = 'date'
    ordering = ('-date', '-time_slot')

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient', 'doctor__user')
