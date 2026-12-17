import pytest
from apps.audit.models import AuditLog

@pytest.mark.django_db
def test_unauthorized_attempt_creates_audit_entry(customer_client):
    res = customer_client.get("/api/v1/payments/summary/")
    assert res.status_code == 403
    assert AuditLog.objects.filter(action="unauthorized").exists()
