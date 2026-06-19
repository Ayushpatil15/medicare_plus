"""DRF API views for doctors app."""
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Doctor, Schedule
from .serializers import DoctorSerializer, DoctorListSerializer, ScheduleSerializer


class DoctorListAPIView(ListAPIView):
    """GET /api/doctors/ — list all available doctors."""
    serializer_class = DoctorListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Doctor.objects.filter(is_available=True).select_related('user')
        spec = self.request.query_params.get('specialization')
        if spec:
            qs = qs.filter(specialization=spec)
        return qs


class DoctorDetailAPIView(RetrieveAPIView):
    """GET /api/doctors/<pk>/ — full doctor detail with schedules."""
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]
    queryset = Doctor.objects.all().select_related('user').prefetch_related('schedules')


class DoctorScheduleAPIView(APIView):
    """GET /api/doctors/<pk>/schedules/ — weekly schedule for a doctor."""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        doctor = Doctor.objects.get(pk=pk)
        schedules = doctor.schedules.filter(is_active=True)
        serializer = ScheduleSerializer(schedules, many=True)
        return Response(serializer.data)


class DoctorAvailableSlotsAPIView(APIView):
    """
    GET /api/doctors/<pk>/slots/?date=YYYY-MM-DD
    Returns available 30-min time slots for a given date,
    excluding already-booked ones.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        from datetime import date as date_type
        from appointments.models import Appointment
        import datetime

        date_str = request.query_params.get('date')
        if not date_str:
            return Response({'error': 'date parameter required (YYYY-MM-DD)'}, status=400)

        try:
            booking_date = datetime.date.fromisoformat(date_str)
        except ValueError:
            return Response({'error': 'Invalid date format'}, status=400)

        day_of_week = booking_date.weekday()  # Monday=0
        try:
            doctor = Doctor.objects.get(pk=pk)
            schedule = doctor.schedules.get(day_of_week=day_of_week, is_active=True)
        except Doctor.DoesNotExist:
            return Response({'error': 'Doctor not found'}, status=404)
        except Schedule.DoesNotExist:
            return Response({'slots': [], 'message': 'Doctor is not available on this day'})

        all_slots = schedule.get_time_slots(interval_minutes=30)
        booked = Appointment.objects.filter(
            doctor=doctor, date=booking_date,
        ).exclude(status='cancelled').values_list('time_slot', flat=True)
        booked_strs = [t.strftime('%H:%M') for t in booked]
        available = [s for s in all_slots if s not in booked_strs]

        return Response({'date': date_str, 'slots': available, 'booked': booked_strs})
