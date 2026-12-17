import pytest

@pytest.mark.django_db
def test_inventory_adjust_negative(admin_client, warehouses, catalog):
    w1, _ = warehouses
    v1 = catalog["variants"][0]
    res = admin_client.post("/api/v1/inventory/adjust/", {
        "warehouse": w1.id, "variant": v1.id, "quantity_delta": -10, "movement_type": "damaged",
    }, format="json")
    assert res.status_code == 200
    assert res.data["inventory"]["quantity_on_hand"] == 40
    assert res.data["inventory"]["quantity_damaged"] == 10
