import pytest

@pytest.mark.django_db
def test_product_create_update_delete(admin_client, catalog):
    res = admin_client.post("/api/v1/products/", {
        "name": "Linen Jacket", "sku": "LIN-100", "category": catalog["category"].id,
        "base_price": "2999.00", "retail_price": "2999.00", "purchase_price": "1200.00",
    }, format="json")
    assert res.status_code == 201
    pid = res.data["id"]
    upd = admin_client.patch(f"/api/v1/products/{pid}/", {"retail_price": "2799.00"}, format="json")
    assert upd.status_code == 200
    assert admin_client.delete(f"/api/v1/products/{pid}/").status_code == 204
