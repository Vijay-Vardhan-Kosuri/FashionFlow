import pytest

@pytest.mark.django_db
def test_cannot_double_refund_return(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "D", "email": "d@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    ret = admin_client.post("/api/v1/returns/", {"order": order.data["id"], "return_type": "refund", "reason": "Issue"}, format="json")
    rid = ret.data["id"]
    admin_client.post(f"/api/v1/returns/{rid}/approve/")
    admin_client.post(f"/api/v1/returns/{rid}/inspect/", {"restock": False}, format="json")
    assert admin_client.post(f"/api/v1/returns/{rid}/complete-refund/").status_code == 200
    assert admin_client.post(f"/api/v1/returns/{rid}/complete-refund/").status_code == 400
