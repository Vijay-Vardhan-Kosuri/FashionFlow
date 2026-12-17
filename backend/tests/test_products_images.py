import pytest

@pytest.mark.django_db
def test_product_image_create(admin_client, catalog):
    res = admin_client.post("/api/v1/products/images/", {
        "product": catalog["product"].id, "image_url": "https://example.com/shirt.jpg", "is_primary": True,
    }, format="json")
    assert res.status_code == 201
