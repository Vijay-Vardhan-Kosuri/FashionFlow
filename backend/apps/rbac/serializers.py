from rest_framework import serializers
from .models import Permission, Role, RolePermission, Store, UserRole


class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = "__all__"


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )
    user_count = serializers.IntegerField(source="user_roles.count", read_only=True)

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "is_system",
            "is_active",
            "parent_role",
            "permissions",
            "permission_codes",
            "user_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["is_system", "created_at", "updated_at"]

    def update(self, instance, validated_data):
        perm_codes = validated_data.pop("permission_codes", None)
        instance = super().update(instance, validated_data)
        if perm_codes is not None and instance.code != "super_admin":
            perms = Permission.objects.filter(code__in=perm_codes)
            RolePermission.objects.filter(role=instance).delete()
            RolePermission.objects.bulk_create(
                [RolePermission(role=instance, permission=p) for p in perms]
            )
        return instance

    def create(self, validated_data):
        perm_codes = validated_data.pop("permission_codes", [])
        role = super().create(validated_data)
        if perm_codes:
            perms = Permission.objects.filter(code__in=perm_codes)
            RolePermission.objects.bulk_create(
                [RolePermission(role=role, permission=p) for p in perms]
            )
        return role


class UserRoleSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)
    store_name = serializers.CharField(source="store.name", read_only=True, default=None)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_code",
            "role_name",
            "store",
            "store_name",
            "warehouse_id",
            "assigned_by",
            "assigned_at",
        ]
        read_only_fields = ["assigned_by", "assigned_at"]
