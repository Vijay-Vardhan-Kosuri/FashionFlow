import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_order_processing_executive_authorized_endpoint(make_user):
    user = make_user("order_processing_executive@test.local", role_code="order_processing_executive", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/orders/")
    assert res.status_code == 200
