from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from apps.audit.services import log_audit
from apps.authentication.models import User
from apps.rbac.permissions import HasRBACPermission
from .models import ApplicationSetting, EmployeeRecord
from .serializers import (
    ApplicationSettingSerializer,
    EmployeeRecordSerializer,
    ManagedUserSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.prefetch_related("user_roles__role").all()
    serializer_class = ManagedUserSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "users.view",
        "retrieve": "users.view",
        "create": "users.manage",
        "update": "users.manage",
        "partial_update": "users.manage",
        "destroy": "users.manage",
        "toggle_active": "users.manage",
        "unlock": "users.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["user_type", "is_active", "is_verified"]
    search_fields = ["email", "first_name", "last_name", "phone"]
    ordering_fields = ["date_joined", "email", "first_name"]

    def perform_create(self, serializer):
        user = serializer.save()
        log_audit(
            action="create",
            module="accounts",
            user=self.request.user,
            record_type="User",
            record_id=user.id,
            description=f"Created user account {user.email}",
            new_value={"email": user.email, "user_type": user.user_type},
            request=self.request,
        )

    @action(detail=True, methods=["post"], url_path="toggle-active")
    def toggle_active(self, request, pk=None):
        target = self.get_object()
        if target == request.user:
            return Response(
                {"error": True, "message": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_state = target.is_active
        target.is_active = not target.is_active
        target.save(update_fields=["is_active", "updated_at"])
        log_audit(
            action="update",
            module="accounts",
            user=request.user,
            record_type="User",
            record_id=target.id,
            description=f"Toggled active state for {target.email} -> {target.is_active}",
            previous_value={"is_active": old_state},
            new_value={"is_active": target.is_active},
            request=request,
        )
        return Response(ManagedUserSerializer(target).data)

    @action(detail=True, methods=["post"])
    def unlock(self, request, pk=None):
        target = self.get_object()
        target.failed_login_attempts = 0
        target.locked_until = None
        target.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])
        log_audit(
            action="update",
            module="accounts",
            user=request.user,
            record_type="User",
            record_id=target.id,
            description=f"Unlocked user account {target.email}",
            request=request,
        )
        return Response(ManagedUserSerializer(target).data)


class EmployeeRecordViewSet(viewsets.ModelViewSet):
    queryset = EmployeeRecord.objects.select_related("user", "store").all()
    serializer_class = EmployeeRecordSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "users.view",
        "retrieve": "users.view",
        "create": "users.manage",
        "update": "users.manage",
        "partial_update": "users.manage",
        "destroy": "users.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["department", "status", "store"]
    search_fields = ["employee_code", "user__email", "user__first_name", "designation"]


class ApplicationSettingViewSet(viewsets.ModelViewSet):
    queryset = ApplicationSetting.objects.all()
    serializer_class = ApplicationSettingSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "dashboard.view",
        "retrieve": "dashboard.view",
        "create": "settings.manage",
        "update": "settings.manage",
        "partial_update": "settings.manage",
        "destroy": "settings.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["category", "is_public"]
    search_fields = ["key", "description"]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.has_rbac_permission("settings.manage"):
            return qs.filter(is_public=True)
        return qs

    def perform_create(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        log_audit(
            action="setting_change",
            module="settings",
            user=self.request.user,
            record_type="ApplicationSetting",
            record_id=obj.id,
            description=f"Created setting {obj.key}",
            new_value={"value": obj.value},
            request=self.request,
        )

    def perform_update(self, serializer):
        old_val = serializer.instance.value
        obj = serializer.save(updated_by=self.request.user)
        log_audit(
            action="setting_change",
            module="settings",
            user=self.request.user,
            record_type="ApplicationSetting",
            record_id=obj.id,
            description=f"Updated setting {obj.key}",
            previous_value={"value": old_val},
            new_value={"value": obj.value},
            request=self.request,
        )
