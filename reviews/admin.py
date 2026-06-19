"""Admin registration for reviews app."""
from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'rating', 'created_at')
    list_filter = ('rating', 'doctor__specialization')
    search_fields = ('patient__username', 'doctor__user__first_name', 'doctor__user__last_name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
