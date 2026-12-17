import pytest

@pytest.mark.django_db
def test_warehouse_crud(admin_client, store):
    res = admin_client.post("/api/v1/warehouses/", {
        "name": "North Hub", "code": "WH-N1", "store": store.id, "city": "Delhi", "capacity_units": 5000,
    }, format="json")
    assert res.status_code == 201
    assert admin_client.get("/api/v1/warehouses/").status_code == 200
