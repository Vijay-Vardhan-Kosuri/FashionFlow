import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_supplier_authorized_endpoint(make_user):
    user = make_user("supplier@test.local", role_code="supplier", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/suppliers/")
    assert res.status_code == 200
