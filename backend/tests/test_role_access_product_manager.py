import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_product_manager_authorized_endpoint(make_user):
    user = make_user("product_manager@test.local", role_code="product_manager", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/products/")
    assert res.status_code == 200
