import pytest

@pytest.mark.django_db
def test_brand_and_collection_crud(admin_client):
    assert admin_client.post("/api/v1/products/brands/", {"name": "KalaCraft"}, format="json").status_code == 201
    assert admin_client.post("/api/v1/products/collections/", {"name": "Winter 2026", "year": 2026}, format="json").status_code == 201
