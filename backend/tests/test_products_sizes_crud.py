import pytest

@pytest.mark.django_db
def test_sizes_crud(admin_client):
    res = admin_client.post("/api/v1/products/sizes/", {"name": "XXL", "code": "2XL", "size_type": "alpha"}, format="json")
    assert res.status_code == 201
    assert admin_client.get("/api/v1/products/sizes/").status_code == 200
