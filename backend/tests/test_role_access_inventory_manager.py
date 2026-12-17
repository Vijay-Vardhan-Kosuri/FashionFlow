import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_inventory_manager_authorized_endpoint(make_user):
    user = make_user("inventory_manager@test.local", role_code="inventory_manager", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/inventory/")
    assert res.status_code == 200
