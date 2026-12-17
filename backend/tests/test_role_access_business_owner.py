import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_business_owner_authorized_endpoint(make_user):
    user = make_user("business_owner@test.local", role_code="business_owner", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/payments/summary/")
    assert res.status_code == 200
