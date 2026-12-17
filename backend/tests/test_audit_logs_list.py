import pytest
from apps.audit.services import log_audit

@pytest.mark.django_db
def test_audit_log_creation_and_filtering(admin_client, admin_user):
    log_audit(action="create", module="products", user=admin_user, description="Created shirt")
    res = admin_client.get("/api/v1/audit/logs/?module=products")
    assert res.status_code == 200 and res.data["count"] == 1
