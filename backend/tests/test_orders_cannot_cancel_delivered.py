import pytest

@pytest.mark.django_db
def test_cannot_cancel_delivered_order(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "B3", "email": "b3@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    oid = order.data["id"]
    admin_client.post(f"/api/v1/orders/{oid}/deliver/")
    assert admin_client.post(f"/api/v1/orders/{oid}/cancel/").status_code == 400
