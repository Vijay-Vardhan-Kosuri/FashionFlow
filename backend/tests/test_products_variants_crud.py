import pytest

@pytest.mark.django_db
def test_variant_creation_and_effective_price(admin_client, catalog):
    res = admin_client.post("/api/v1/products/variants/", {
        "product": catalog["product"].id, "size": catalog["sizes"][0].id, "color": catalog["colors"][1].id,
        "sku": "OX-001-M-WHT", "price": "1600.00", "discounted_price": "1350.00",
    }, format="json")
    assert res.status_code == 201
    assert res.data["effective_price"] == "1350.00"
