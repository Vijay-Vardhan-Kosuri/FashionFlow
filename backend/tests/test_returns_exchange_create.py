import pytest

@pytest.mark.django_db
def test_create_exchange_return(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "Ex", "email": "ex@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    ret = admin_client.post("/api/v1/returns/", {
        "order": order.data["id"], "return_type": "exchange", "reason": "Need larger size",
        "exchange_variant": catalog["variants"][1].id,
    }, format="json")
    assert ret.status_code == 201 and ret.data["exchange"]["new_variant"] == catalog["variants"][1].id
