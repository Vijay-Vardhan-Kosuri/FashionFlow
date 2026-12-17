import pytest

@pytest.mark.django_db
def test_product_search_and_filter(admin_client, catalog):
    res = admin_client.get("/api/v1/products/?search=Oxford&gender=men")
    assert res.status_code == 200
    assert res.data["count"] == 1
