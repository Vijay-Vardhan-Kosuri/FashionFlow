import pytest

@pytest.mark.django_db
def test_warehouse_utilization_calculated(admin_client, warehouses, catalog):
    w1, _ = warehouses
    res = admin_client.get(f"/api/v1/warehouses/{w1.id}/")
    assert res.status_code == 200
    assert res.data["total_units"] == 80
