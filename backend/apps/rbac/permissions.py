from rest_framework.permissions import BasePermission
from apps.audit.services import log_audit


def _record_unauthorized(request, view, permission_code):
    try:
        log_audit(
            action="unauthorized",
            module="rbac",
            user=request.user if request.user.is_authenticated else None,
            record_type=view.__class__.__name__,
            description=f"Denied access requiring '{permission_code}' on {request.method} {request.path}",
            request=request,
        )
    except Exception:
        pass


class HasRBACPermission(BasePermission):
    """Enforces permission code declared on view.required_permission or view.action_permissions."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True

        action_perms = getattr(view, "action_permissions", None)
        action = getattr(view, "action", None)
        required = None
        if action_perms and action in action_perms:
            required = action_perms[action]
        if required is None:
            required = getattr(view, "required_permission", None)

        if not required:
            return True
        if isinstance(required, (list, tuple, set)):
            allowed = any(user.has_rbac_permission(code) for code in required)
            if not allowed:
                _record_unauthorized(request, view, "|".join(required))
            return allowed

        allowed = user.has_rbac_permission(required)
        if not allowed:
            _record_unauthorized(request, view, required)
        return allowed


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(user.is_superuser or user.user_roles.filter(role__code="super_admin").exists())
