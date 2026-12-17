import pytest
from apps.inventory.models import Inventory

@pytest.mark.django_db
def test_full_warehouse_transfer_workflow(admin_client, warehouses, catalog):
    w1, w2 = warehouses
    v1 = catalog["variants"][0]
    tr = admin_client.post("/api/v1/inventory/transfers/", {
        "source_warehouse": w1.id, "destination_warehouse": w2.id, "variant": v1.id, "quantity": 10,
    }, format="json")
    assert tr.status_code == 201
    tid = tr.data["id"]
    assert admin_client.post(f"/api/v1/inventory/transfers/{tid}/approve/").data["status"] == "approved"
    assert admin_client.post(f"/api/v1/inventory/transfers/{tid}/dispatch/").data["status"] == "dispatched"
    assert admin_client.post(f"/api/v1/inventory/transfers/{tid}/receive/").data["status"] == "received"
    assert Inventory.objects.get(warehouse=w1, variant=v1).quantity_on_hand == 40
    assert Inventory.objects.get(warehouse=w2, variant=v1).quantity_on_hand == 10
