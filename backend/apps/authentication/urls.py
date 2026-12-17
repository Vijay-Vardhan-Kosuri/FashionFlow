from django.urls import path
from .views import (
    ChangePasswordView,
    CustomTokenRefreshView,
    ForgotPasswordView,
    LoginView,
    LogoutView,
    MeView,
    MyLoginHistoryView,
    MySessionsView,
    RegisterView,
    ResetPasswordView,
    RevokeSessionView,
    VerifyEmailView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("token/refresh/", CustomTokenRefreshView.as_view(), name="auth-token-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),
    path("password-reset/", ResetPasswordView.as_view(), name="auth-password-reset"),
    path("verify-email/", VerifyEmailView.as_view(), name="auth-verify-email"),
    path("login-history/", MyLoginHistoryView.as_view(), name="auth-login-history"),
    path("sessions/", MySessionsView.as_view(), name="auth-sessions"),
    path("sessions/<int:pk>/revoke/", RevokeSessionView.as_view(), name="auth-session-revoke"),
]
