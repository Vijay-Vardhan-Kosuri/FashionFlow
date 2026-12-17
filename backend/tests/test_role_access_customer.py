import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_customer_authorized_endpoint(make_user):
    user = make_user("customer@test.local", role_code="customer", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/products/")
    assert res.status_code == 200
