import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_inventory_manager_can_view_stock_but_not_finance(make_user, warehouses):
    user = make_user("inv@test.local", role_code="inventory_manager", user_type="employee")
    client = APIClient()
    client.force_authenticate(user=user)
    assert client.get("/api/v1/inventory/").status_code == 200
    assert client.get("/api/v1/payments/summary/").status_code == 403
