import pytest

@pytest.mark.django_db
def test_category_and_subcategory(admin_client):
    cat = admin_client.post("/api/v1/products/categories/", {"name": "Footwear"}, format="json")
    assert cat.status_code == 201
    sub = admin_client.post("/api/v1/products/subcategories/", {"category": cat.data["id"], "name": "Sneakers"}, format="json")
    assert sub.status_code == 201
