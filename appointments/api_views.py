"""DRF API views for appointments app."""
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Appointment
from .serializers import AppointmentSerializer


class AppointmentListCreateAPIView(ListCreateAPIView):
    """GET /api/appointments/ — list (scoped) | POST — create."""
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related('patient', 'doctor__user')
        if user.is_patient:
            return qs.filter(patient=user)
        elif user.is_doctor:
            return qs.filter(doctor__user=user)
        return qs  # admin

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)


class AppointmentRetrieveUpdateAPIView(RetrieveUpdateAPIView):
    """GET|PATCH /api/appointments/<pk>/"""
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related('patient', 'doctor__user')
        if user.is_patient:
            return qs.filter(patient=user)
        elif user.is_doctor:
            return qs.filter(doctor__user=user)
        return qs


class AppointmentCancelAPIView(APIView):
    """POST /api/appointments/<pk>/cancel/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        user = request.user
        appt = get_object_or_404(Appointment, pk=pk)
        if user.is_patient and appt.patient != user:
            return Response({'error': 'Not your appointment.'}, status=status.HTTP_403_FORBIDDEN)
        if user.is_doctor and appt.doctor.user != user:
            return Response({'error': 'Not your appointment.'}, status=status.HTTP_403_FORBIDDEN)
        if not appt.is_cancellable:
            return Response({'error': 'Appointment cannot be cancelled.'}, status=status.HTTP_400_BAD_REQUEST)
        appt.status = Appointment.STATUS_CANCELLED
        appt.save()
        return Response({'status': 'cancelled'})
