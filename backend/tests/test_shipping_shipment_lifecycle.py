import pytest

@pytest.mark.django_db
def test_shipment_create_and_deliver(admin_client, catalog, warehouses, shipping_method):
    c = admin_client.post("/api/v1/customers/", {"full_name": "Sh", "email": "sh@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    sh = admin_client.post("/api/v1/shipping/shipments/", {"order": order.data["id"], "method": shipping_method.id, "carrier": "BlueDart"}, format="json")
    assert sh.status_code == 201
    sid = sh.data["id"]
    assert admin_client.post(f"/api/v1/shipping/shipments/{sid}/update-status/", {"status": "dispatched"}, format="json").data["status"] == "dispatched"
    assert admin_client.post(f"/api/v1/shipping/shipments/{sid}/update-status/", {"status": "delivered"}, format="json").data["status"] == "delivered"
