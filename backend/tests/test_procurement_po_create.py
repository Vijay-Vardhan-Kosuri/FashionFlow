import pytest

@pytest.mark.django_db
def test_create_po_calculates_totals(admin_client, supplier, warehouses, catalog):
    res = admin_client.post("/api/v1/procurement/purchase-orders/", {
        "supplier": supplier.id, "warehouse": warehouses[0].id,
        "items": [{"variant": catalog["variants"][0].id, "ordered_qty": 10, "unit_cost": "500.00"}],
    }, format="json")
    assert res.status_code == 201
    assert res.data["subtotal"] == "5000.00"
    assert res.data["total_amount"] == "5600.00"
