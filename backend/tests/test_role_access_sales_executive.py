import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_sales_executive_authorized_endpoint(make_user):
    user = make_user("sales_executive@test.local", role_code="sales_executive", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/orders/")
    assert res.status_code == 200
