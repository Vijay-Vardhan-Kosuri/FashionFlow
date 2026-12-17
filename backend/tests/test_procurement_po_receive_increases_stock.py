import pytest
from apps.inventory.models import Inventory

@pytest.mark.django_db
def test_po_receive_updates_inventory(admin_client, supplier, warehouses, catalog):
    v1 = catalog["variants"][0]
    po = admin_client.post("/api/v1/procurement/purchase-orders/", {
        "supplier": supplier.id, "warehouse": warehouses[0].id,
        "items": [{"variant": v1.id, "ordered_qty": 20, "unit_cost": "500.00"}],
    }, format="json")
    pid = po.data["id"]
    admin_client.post(f"/api/v1/procurement/purchase-orders/{pid}/approve/")
    rec = admin_client.post(f"/api/v1/procurement/purchase-orders/{pid}/receive/")
    assert rec.status_code == 200 and rec.data["status"] == "received"
    assert Inventory.objects.get(warehouse=warehouses[0], variant=v1).quantity_on_hand == 70
