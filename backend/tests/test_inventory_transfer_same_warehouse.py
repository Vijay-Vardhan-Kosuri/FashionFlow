import pytest

@pytest.mark.django_db
def test_transfer_same_warehouse_rejected(admin_client, warehouses, catalog):
    w1, _ = warehouses
    res = admin_client.post("/api/v1/inventory/transfers/", {
        "source_warehouse": w1.id, "destination_warehouse": w1.id, "variant": catalog["variants"][0].id, "quantity": 5,
    }, format="json")
    assert res.status_code == 400
