import pytest
from apps.inventory.models import Inventory

@pytest.mark.django_db
def test_order_cancel_restores_stock(admin_client, catalog, warehouses):
    v1 = catalog["variants"][0]
    c = admin_client.post("/api/v1/customers/", {"full_name": "B2", "email": "b2@test.local"}, format="json")
    order = admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": v1.id, "quantity": 5}]}, format="json")
    assert Inventory.objects.get(warehouse=warehouses[0], variant=v1).quantity_on_hand == 45
    res = admin_client.post(f"/api/v1/orders/{order.data['id']}/cancel/")
    assert res.status_code == 200 and res.data["status"] == "cancelled"
    assert Inventory.objects.get(warehouse=warehouses[0], variant=v1).quantity_on_hand == 50
