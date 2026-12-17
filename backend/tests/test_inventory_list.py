import pytest

@pytest.mark.django_db
def test_inventory_list_returns_items(admin_client, catalog):
    res = admin_client.get("/api/v1/inventory/")
    assert res.status_code == 200 and res.data["count"] == 2
