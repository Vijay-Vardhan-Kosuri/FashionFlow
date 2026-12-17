import pytest
from apps.rbac.models import Role

@pytest.mark.django_db
def test_assign_role_to_user(admin_client, make_user):
    u = make_user("emp1@test.local", role_code="sales_executive", user_type="employee")
    role = Role.objects.get(code="inventory_manager")
    res = admin_client.post("/api/v1/rbac/user-roles/", {"user": u.id, "role": role.id}, format="json")
    assert res.status_code == 201
    assert u.has_rbac_permission("inventory.adjust") is True
