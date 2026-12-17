import pytest

@pytest.mark.django_db
def test_product_publish_and_archive(admin_client, catalog):
    pid = catalog["product"].id
    assert admin_client.post(f"/api/v1/products/{pid}/archive/").data["status"] == "archived"
    assert admin_client.post(f"/api/v1/products/{pid}/publish/").data["status"] == "active"
