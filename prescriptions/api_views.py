"""DRF API views for prescriptions."""
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated, BasePermission
from .models import Prescription
from .serializers import PrescriptionSerializer


class IsDoctor(BasePermission):
    """Custom permission: only users with role='doctor' can write."""
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.is_doctor


class PrescriptionListCreateAPIView(ListCreateAPIView):
    """GET /api/prescriptions/ | POST /api/prescriptions/"""
    serializer_class = PrescriptionSerializer
    permission_classes = [IsDoctor]

    def get_queryset(self):
        user = self.request.user
        qs = Prescription.objects.select_related('appointment__patient', 'appointment__doctor__user')
        if user.is_patient:
            return qs.filter(appointment__patient=user)
        elif user.is_doctor:
            return qs.filter(appointment__doctor__user=user)
        return qs


class PrescriptionRetrieveUpdateAPIView(RetrieveUpdateAPIView):
    """GET|PUT /api/prescriptions/<pk>/"""
    serializer_class = PrescriptionSerializer
    permission_classes = [IsDoctor]

    def get_queryset(self):
        user = self.request.user
        qs = Prescription.objects.select_related('appointment__patient', 'appointment__doctor__user')
        if user.is_patient:
            return qs.filter(appointment__patient=user)
        elif user.is_doctor:
            return qs.filter(appointment__doctor__user=user)
        return qs
