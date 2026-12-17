import secrets
from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from apps.audit.services import log_audit
from apps.core.utils import get_client_ip
from .models import EmailVerificationToken, LoginHistory, PasswordResetToken, User, UserSession
from .serializers import (
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    RegisterSerializer,
    ResetPasswordSerializer,
    UserSessionSerializer,
    UserSummarySerializer,
)


def _assign_customer_role(user):
    from apps.rbac.models import Role, UserRole
    customer_role = Role.objects.filter(code="customer").first()
    if customer_role:
        UserRole.objects.get_or_create(user=user, role=customer_role)


def _ensure_customer_profile(user):
    from apps.customers.models import Customer
    Customer.objects.get_or_create(
        user=user,
        defaults={
            "full_name": user.get_full_name() or user.email,
            "email": user.email,
            "phone": user.phone,
        },
    )


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        _assign_customer_role(user)
        _ensure_customer_profile(user)
        token = secrets.token_urlsafe(32)
        EmailVerificationToken.objects.create(
            user=user,
            token=token,
            expires_at=timezone.now() + timedelta(hours=24),
        )
        refresh = RefreshToken.for_user(user)
        log_audit(
            action="create",
            module="authentication",
            user=user,
            record_type="User",
            record_id=user.id,
            description=f"Customer registered: {user.email}",
            request=request,
        )
        return Response(
            {
                "user": UserSummarySerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "verification_token": token,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ip = get_client_ip(request) or None
        ua = (request.META.get("HTTP_USER_AGENT", "") or "")[:255]

        user = serializer.validated_data.get("user")
        if not user:
            failed_user = serializer.validated_data.get("failed_user")
            email_attempted = serializer.validated_data.get("email_attempted", "")
            if failed_user:
                failed_user.register_failed_login()
            LoginHistory.objects.create(
                user=failed_user,
                email_attempted=email_attempted,
                success=False,
                failure_reason="Invalid credentials",
                ip_address=ip,
                user_agent=ua,
            )
            log_audit(
                action="login_failed",
                module="authentication",
                user=failed_user,
                record_type="User",
                record_id=failed_user.id if failed_user else "",
                description=f"Failed login attempt for {email_attempted}",
                request=request,
            )
            return Response(
                {"error": True, "message": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.reset_failed_logins(ip_address=ip)
        refresh = RefreshToken.for_user(user)
        session = UserSession.objects.create(
            user=user,
            session_token=secrets.token_urlsafe(32),
            ip_address=ip,
            user_agent=ua,
        )
        LoginHistory.objects.create(
            user=user,
            email_attempted=user.email,
            success=True,
            ip_address=ip,
            user_agent=ua,
        )
        log_audit(
            action="login",
            module="authentication",
            user=user,
            record_type="User",
            record_id=user.id,
            description=f"User logged in: {user.email}",
            request=request,
        )
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "session_id": session.id,
                "user": UserSummarySerializer(user).data,
            }
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        session_id = request.data.get("session_id")
        if session_id:
            UserSession.objects.filter(id=session_id, user=request.user).update(
                is_active=False, ended_at=timezone.now()
            )
        log_audit(
            action="logout",
            module="authentication",
            user=request.user,
            record_type="User",
            record_id=request.user.id,
            description=f"User logged out: {request.user.email}",
            request=request,
        )
        return Response({"message": "Logged out successfully."})


class CustomTokenRefreshView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        allowed = {"first_name", "last_name", "phone", "username"}
        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserSummarySerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit(
            action="update",
            module="authentication",
            user=request.user,
            record_type="User",
            record_id=request.user.id,
            description="Updated own profile",
            new_value=data,
            request=request,
        )
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"error": True, "message": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at", "updated_at"])
        log_audit(
            action="update",
            module="authentication",
            user=user,
            record_type="User",
            record_id=user.id,
            description="Password changed",
            request=request,
        )
        return Response({"message": "Password changed successfully."})


class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email).first()
        token_value = None
        if user:
            token_value = secrets.token_urlsafe(32)
            PasswordResetToken.objects.create(
                user=user,
                token=token_value,
                expires_at=timezone.now() + timedelta(hours=1),
            )
        payload = {"message": "If an account exists for that email, a reset token has been generated."}
        if token_value:
            payload["reset_token"] = token_value
        return Response(payload)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = PasswordResetToken.objects.filter(token=serializer.validated_data["token"]).select_related("user").first()
        if not record or not record.is_valid():
            return Response(
                {"error": True, "message": "Invalid or expired reset token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = record.user
        user.set_password(serializer.validated_data["new_password"])
        user.password_changed_at = timezone.now()
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save()
        record.used_at = timezone.now()
        record.save(update_fields=["used_at"])
        return Response({"message": "Password has been reset successfully."})


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = request.data.get("token", "")
        record = EmailVerificationToken.objects.filter(token=token).select_related("user").first()
        if not record or not record.is_valid():
            return Response(
                {"error": True, "message": "Invalid or expired verification token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        record.user.is_verified = True
        record.user.save(update_fields=["is_verified", "updated_at"])
        record.used_at = timezone.now()
        record.save(update_fields=["used_at"])
        return Response({"message": "Email verified successfully."})


class MyLoginHistoryView(generics.ListAPIView):
    serializer_class = LoginHistorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return LoginHistory.objects.filter(user=self.request.user)


class MySessionsView(generics.ListAPIView):
    serializer_class = UserSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user, is_active=True)


class RevokeSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        updated = UserSession.objects.filter(pk=pk, user=request.user).update(
            is_active=False, ended_at=timezone.now()
        )
        if not updated:
            return Response({"error": True, "message": "Session not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"message": "Session revoked."})
