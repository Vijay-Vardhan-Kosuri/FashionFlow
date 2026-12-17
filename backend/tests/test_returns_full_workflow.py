import pytest

@pytest.mark.django_db
def test_return_approve_inspect_refund(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "Ret", "email": "ret@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    oi = order.data["items"][0]["id"]
    ret = admin_client.post("/api/v1/returns/", {
        "order": order.data["id"], "return_type": "refund", "reason": "Wrong size",
        "items": [{"order_item": oi, "quantity": 1}],
    }, format="json")
    assert ret.status_code == 201
    rid = ret.data["id"]
    assert admin_client.post(f"/api/v1/returns/{rid}/approve/").data["status"] == "approved"
    assert admin_client.post(f"/api/v1/returns/{rid}/inspect/", {"restock": True}, format="json").data["status"] == "refund_initiated"
    assert admin_client.post(f"/api/v1/returns/{rid}/complete-refund/").data["status"] == "refunded"
