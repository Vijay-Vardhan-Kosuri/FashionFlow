import pytest

@pytest.mark.django_db
def test_product_attribute_create(admin_client, catalog):
    res = admin_client.post("/api/v1/products/attributes/", {
        "product": catalog["product"].id, "key": "Fit", "value": "Slim Fit",
    }, format="json")
    assert res.status_code == 201
