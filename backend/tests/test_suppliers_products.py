import pytest

@pytest.mark.django_db
def test_supplier_product_link(admin_client, supplier, catalog):
    res = admin_client.post("/api/v1/suppliers/products/", {
        "supplier": supplier.id, "variant": catalog["variants"][0].id, "unit_cost": "650.00", "min_order_qty": 20,
    }, format="json")
    assert res.status_code == 201
