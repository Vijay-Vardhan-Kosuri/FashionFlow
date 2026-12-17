from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from apps.audit.services import log_audit
from .models import Permission, Role, RolePermission, Store, UserRole
from .permissions import HasRBACPermission
from .serializers import (
    PermissionSerializer,
    RoleSerializer,
    StoreSerializer,
    UserRoleSerializer,
)


class StoreViewSet(viewsets.ModelViewSet):
    queryset = Store.objects.all()
    serializer_class = StoreSerializer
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
    filterset_fields = ["is_active", "city", "country"]
    search_fields = ["name", "code", "city"]


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "roles.view",
        "retrieve": "roles.view",
        "create": "roles.manage",
        "update": "roles.manage",
        "partial_update": "roles.manage",
        "destroy": "roles.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["module"]
    search_fields = ["code", "name", "module"]
    pagination_class = None


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "roles.view",
        "retrieve": "roles.view",
        "create": "roles.manage",
        "update": "roles.manage",
        "partial_update": "roles.manage",
        "destroy": "roles.manage",
        "set_permissions": "roles.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["is_active", "is_system"]
    search_fields = ["name", "code", "description"]

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        if role.is_system or role.code == "super_admin":
            return Response(
                {"error": True, "message": "System roles cannot be deleted."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"], url_path="set-permissions")
    def set_permissions(self, request, pk=None):
        role = self.get_object()
        if role.code == "super_admin":
            return Response(
                {"error": True, "message": "Super Admin permissions cannot be restricted."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        perm_codes = request.data.get("permission_codes", [])
        if not isinstance(perm_codes, list):
            return Response(
                {"error": True, "message": "permission_codes must be a list."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_codes = list(role.permissions.values_list("code", flat=True))
        perms = Permission.objects.filter(code__in=perm_codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p) for p in perms]
        )
        new_codes = list(perms.values_list("code", flat=True))
        log_audit(
            action="permission_change",
            module="rbac",
            user=request.user,
            record_type="Role",
            record_id=role.id,
            description=f"Updated permissions for role {role.name}",
            previous_value={"permissions": old_codes},
            new_value={"permissions": new_codes},
            request=request,
        )
        role = Role.objects.prefetch_related("permissions").get(pk=role.pk)
        return Response(RoleSerializer(role).data)


class UserRoleViewSet(viewsets.ModelViewSet):
    queryset = UserRole.objects.select_related("user", "role", "store").all()
    serializer_class = UserRoleSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "roles.view",
        "retrieve": "roles.view",
        "create": "roles.manage",
        "destroy": "roles.manage",
    }
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["user", "role", "store"]

    def perform_create(self, serializer):
        role = serializer.validated_data["role"]
        user = serializer.validated_data["user"]
        if role.code == "super_admin" and not (
            self.request.user.is_superuser
            or self.request.user.user_roles.filter(role__code="super_admin").exists()
        ):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only a Super Admin can assign the Super Admin role.")
        obj = serializer.save(assigned_by=self.request.user)
        log_audit(
            action="role_change",
            module="rbac",
            user=self.request.user,
            record_type="UserRole",
            record_id=obj.id,
            description=f"Assigned role '{role.name}' to {user.email}",
            new_value={"user": user.email, "role": role.code},
            request=self.request,
        )

    def perform_destroy(self, instance):
        if instance.role.code == "super_admin" and instance.user == self.request.user:
            from rest_framework.exceptions import ValidationError
            raise ValidationError("You cannot remove your own Super Admin role.")
        log_audit(
            action="role_change",
            module="rbac",
            user=self.request.user,
            record_type="UserRole",
            record_id=instance.id,
            description=f"Removed role '{instance.role.name}' from {instance.user.email}",
            previous_value={"user": instance.user.email, "role": instance.role.code},
            request=self.request,
        )
        instance.delete()
