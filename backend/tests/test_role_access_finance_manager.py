import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_finance_manager_authorized_endpoint(make_user):
    user = make_user("finance_manager@test.local", role_code="finance_manager", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/payments/summary/")
    assert res.status_code == 200
