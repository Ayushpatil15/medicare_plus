"""Admin registration for doctors app."""
from django.contrib import admin
from .models import Doctor, Schedule


class ScheduleInline(admin.TabularInline):
    model = Schedule
    extra = 1
    fields = ('day_of_week', 'start_time', 'end_time', 'is_active')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    inlines = [ScheduleInline]
    list_display = ('user', 'specialization', 'qualification', 'experience_years',
                    'consultation_fee', 'rating', 'is_available')
    list_filter = ('specialization', 'is_available')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'specialization')
    readonly_fields = ('rating', 'created_at')
    ordering = ('-rating',)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'day_of_week', 'start_time', 'end_time', 'is_active')
    list_filter = ('day_of_week', 'is_active')
