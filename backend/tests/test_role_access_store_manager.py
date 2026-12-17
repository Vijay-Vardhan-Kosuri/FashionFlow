import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_store_manager_authorized_endpoint(make_user):
    user = make_user("store_manager@test.local", role_code="store_manager", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/orders/")
    assert res.status_code == 200
