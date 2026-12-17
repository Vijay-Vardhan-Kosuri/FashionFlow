from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import LoginHistory, User, UserSession


class UserSummarySerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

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
            "is_superuser",
            "is_verified",
            "failed_login_attempts",
            "locked_until",
            "last_login",
            "date_joined",
            "roles",
            "permissions",
        ]
        read_only_fields = [
            "id",
            "is_superuser",
            "failed_login_attempts",
            "locked_until",
            "last_login",
            "date_joined",
            "roles",
            "permissions",
        ]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.email

    def get_roles(self, obj):
        return list(
            obj.user_roles.select_related("role").values(
                "role__id", "role__code", "role__name", "store_id", "warehouse_id"
            )
        )

    def get_permissions(self, obj):
        return obj.get_permission_codes()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["email", "first_name", "last_name", "phone", "password", "password_confirm"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = User.objects.create_user(
            password=password,
            user_type="customer",
            is_verified=False,
            **validated_data,
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password", "")
        user = User.objects.filter(email__iexact=email).first()
        if user and user.is_locked():
            raise serializers.ValidationError(
                "Account is temporarily locked due to multiple failed login attempts. Please try again later."
            )
        if user and not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")
        auth_user = authenticate(email=email, password=password)
        if auth_user is None:
            attrs["failed_user"] = user
            attrs["email_attempted"] = email
            return attrs
        attrs["user"] = auth_user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "New passwords do not match."})
        return attrs


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return attrs


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = ["id", "email_attempted", "success", "failure_reason", "ip_address", "user_agent", "created_at"]


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ["id", "session_token", "ip_address", "user_agent", "is_active", "created_at", "last_activity", "ended_at"]
