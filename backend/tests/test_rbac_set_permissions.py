import pytest
from apps.rbac.models import Role

@pytest.mark.django_db
def test_set_role_permissions_audits(admin_client, seed_rbac):
    role = Role.objects.get(code="sales_executive")
    res = admin_client.post(f"/api/v1/rbac/roles/{role.id}/set-permissions/", {
        "permission_codes": ["dashboard.view", "products.view", "orders.view"],
    }, format="json")
    assert res.status_code == 200
    assert len(res.data["permissions"]) == 3
