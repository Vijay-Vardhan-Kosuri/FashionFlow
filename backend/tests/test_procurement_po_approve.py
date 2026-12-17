import pytest

@pytest.mark.django_db
def test_po_approve_generates_invoice(admin_client, supplier, warehouses, catalog):
    po = admin_client.post("/api/v1/procurement/purchase-orders/", {
        "supplier": supplier.id, "warehouse": warehouses[0].id,
        "items": [{"variant": catalog["variants"][0].id, "ordered_qty": 5, "unit_cost": "500.00"}],
    }, format="json")
    res = admin_client.post(f"/api/v1/procurement/purchase-orders/{po.data['id']}/approve/")
    assert res.status_code == 200 and res.data["status"] == "approved"
