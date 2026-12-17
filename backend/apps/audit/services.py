from typing import Any, Optional
from apps.core.utils import get_client_ip
from .middleware import get_current_request
from .models import AuditLog


def log_audit(
    *,
    action: str,
    module: str,
    user=None,
    record_type: str = "",
    record_id: Any = "",
    description: str = "",
    previous_value: Optional[dict] = None,
    new_value: Optional[dict] = None,
    request=None,
) -> AuditLog:
    req = request or get_current_request()
    actor = user
    if actor is None and req is not None and getattr(req, "user", None) and req.user.is_authenticated:
        actor = req.user
    ip = get_client_ip(req) or None
    ua = ""
    if req is not None:
        ua = (req.META.get("HTTP_USER_AGENT", "") or "")[:255]
    return AuditLog.objects.create(
        user=actor,
        action=action,
        module=module,
        record_type=record_type,
        record_id=str(record_id) if record_id != "" and record_id is not None else "",
        description=description,
        previous_value=previous_value,
        new_value=new_value,
        ip_address=ip,
        user_agent=ua,
    )
