from rest_framework import serializers
from apps.authentication.models import User
from apps.rbac.models import Role, UserRole
from .models import ApplicationSetting, EmployeeRecord, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        exclude = ["user"]


class EmployeeRecordSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.SerializerMethodField()
    store_name = serializers.CharField(source="store.name", read_only=True, default=None)

    class Meta:
        model = EmployeeRecord
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "employee_code",
            "department",
            "designation",
            "hire_date",
            "salary",
            "status",
            "store",
            "store_name",
            "created_at",
            "updated_at",
        ]

    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.email


class ManagedUserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    role_codes = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "user_type",
            "is_active",
            "is_verified",
            "is_superuser",
            "failed_login_attempts",
            "locked_until",
            "last_login",
            "date_joined",
            "roles",
            "role_codes",
            "password",
        ]
        read_only_fields = ["is_superuser", "failed_login_attempts", "locked_until", "last_login", "date_joined"]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.email

    def get_roles(self, obj):
        return list(
            obj.user_roles.select_related("role").values("role__id", "role__code", "role__name")
        )

    def create(self, validated_data):
        role_codes = validated_data.pop("role_codes", [])
        password = validated_data.pop("password", "Fashion@123")
        user = User.objects.create_user(password=password, **validated_data)
        UserProfile.objects.get_or_create(user=user)
        if role_codes:
            for role in Role.objects.filter(code__in=role_codes):
                UserRole.objects.get_or_create(user=user, role=role)
        return user

    def update(self, instance, validated_data):
        role_codes = validated_data.pop("role_codes", None)
        password = validated_data.pop("password", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        if password:
            instance.set_password(password)
        instance.save()
        if role_codes is not None:
            UserRole.objects.filter(user=instance).delete()
            for role in Role.objects.filter(code__in=role_codes):
                UserRole.objects.get_or_create(user=instance, role=role)
        return instance


class ApplicationSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationSetting
        fields = ["id", "key", "value", "category", "description", "is_public", "updated_by", "updated_at"]
        read_only_fields = ["updated_by", "updated_at"]
