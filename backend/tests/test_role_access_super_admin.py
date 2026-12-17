import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_super_admin_authorized_endpoint(make_user):
    user = make_user("super_admin@test.local", role_code="super_admin", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/rbac/roles/")
    assert res.status_code == 200
