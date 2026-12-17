import pytest

@pytest.mark.django_db
def test_reject_return(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "J", "email": "j@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    ret = admin_client.post("/api/v1/returns/", {"order": order.data["id"], "reason": "Used item"}, format="json")
    res = admin_client.post(f"/api/v1/returns/{ret.data['id']}/reject/", {"reason": "Worn"}, format="json")
    assert res.status_code == 200 and res.data["status"] == "rejected"
