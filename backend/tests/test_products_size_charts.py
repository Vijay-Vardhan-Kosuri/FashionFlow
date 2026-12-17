import pytest

@pytest.mark.django_db
def test_size_chart_create(admin_client, catalog):
    res = admin_client.post("/api/v1/products/size-charts/", {
        "name": "Men Shirts", "category": catalog["category"].id, "chart_data": [{"size": "M", "chest": 40}],
    }, format="json")
    assert res.status_code == 201
