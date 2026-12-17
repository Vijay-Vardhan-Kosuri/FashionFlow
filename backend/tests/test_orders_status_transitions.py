import pytest

@pytest.mark.django_db
def test_order_full_fulfillment_transitions(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "Buyer", "email": "b@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {
        "customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}],
    }, format="json")
    oid = order.data["id"]
    for step, expected in [("confirm", "confirmed"), ("process", "processing"), ("pack", "packed"), ("ship", "shipped"), ("deliver", "delivered")]:
        r = admin_client.post(f"/api/v1/orders/{oid}/{step}/")
        assert r.status_code == 200 and r.data["status"] == expected
