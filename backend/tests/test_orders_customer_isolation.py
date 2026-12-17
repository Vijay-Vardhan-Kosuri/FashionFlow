import pytest

@pytest.mark.django_db
def test_customer_only_sees_own_orders(admin_client, customer_client, catalog, warehouses):
    other = admin_client.post("/api/v1/customers/", {"full_name": "Other", "email": "other@test.local"}, format="json")
    admin_client.post("/api/v1/orders/", {"customer": other.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    res = customer_client.get("/api/v1/orders/")
    assert res.status_code == 200 and res.data["count"] == 0
