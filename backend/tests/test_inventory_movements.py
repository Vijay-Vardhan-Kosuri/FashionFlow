import pytest

@pytest.mark.django_db
def test_adjustment_records_movement(admin_client, warehouses, catalog):
    w1, _ = warehouses
    v1 = catalog["variants"][0]
    admin_client.post("/api/v1/inventory/adjust/", {"warehouse": w1.id, "variant": v1.id, "quantity_delta": 5}, format="json")
    mov = admin_client.get("/api/v1/inventory/movements/")
    assert mov.status_code == 200 and mov.data["count"] == 1
