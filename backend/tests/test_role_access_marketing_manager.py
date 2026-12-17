import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_marketing_manager_authorized_endpoint(make_user):
    user = make_user("marketing_manager@test.local", role_code="marketing_manager", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/discounts/coupons/")
    assert res.status_code == 200
