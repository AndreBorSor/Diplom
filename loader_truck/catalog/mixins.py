from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model

from .models import Machine, Maintenance, Complaint

User = get_user_model()


def _is_manager(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    if hasattr(user, "is_manager"):
        return user.is_manager()
    return False


def _is_client(user):
    if not user.is_authenticated:
        return False
    if hasattr(user, "is_client"):
        return user.is_client()
    return False


def _is_service(user):
    if not user.is_authenticated:
        return False
    if hasattr(user, "is_service"):
        return user.is_service()
    return False


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return _is_manager(self.request.user)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied
        return super().handle_no_permission()


class MachineAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = Machine.objects.select_related(
            "machine_model",
            "engine_model",
            "transmission_model",
            "drive_axle_model",
            "steering_axle_model",
            "service_company",
            "client",
        )
        user = self.request.user
        if _is_manager(user):
            return qs
        if _is_client(user):
            return qs.filter(client=user)
        if _is_service(user):
            return qs.filter(service_company=user)
        return qs.none()


class MaintenanceAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = Maintenance.objects.select_related(
            "machine",
            "service_company",
            "type",
        )
        user = self.request.user
        if _is_manager(user):
            return qs
        if _is_client(user):
            return qs.filter(machine__client=user)
        if _is_service(user):
            return qs.filter(service_company=user)
        return qs.none()


class ComplaintAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = Complaint.objects.select_related(
            "machine",
            "service_company",
            "failure_node",
            "recovery_method",
        )
        user = self.request.user
        if _is_manager(user):
            return qs
        if _is_client(user):
            return qs.filter(machine__client=user)
        if _is_service(user):
            return qs.filter(service_company=user)
        return qs.none()


class CanEditMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        if _is_manager(user):
            return True
        model = getattr(self, "model", None)
        if model is Maintenance:
            return _is_client(user) or _is_service(user)
        if model is Complaint:
            return _is_service(user)
        if model is Machine:
            return _is_manager(user)
        return False

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied
        return super().handle_no_permission()
