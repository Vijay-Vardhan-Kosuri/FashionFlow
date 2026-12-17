import pytest

@pytest.mark.django_db
def test_cart_item_lifecycle(customer_client, catalog):
    v1 = catalog["variants"][0]
    add = customer_client.post("/api/v1/cart/items/", {"variant": v1.id, "quantity": 2}, format="json")
    assert add.status_code == 200 and len(add.data["items"]) == 1
    item_id = add.data["items"][0]["id"]
    upd = customer_client.patch(f"/api/v1/cart/items/{item_id}/", {"quantity": 3}, format="json")
    assert upd.data["items"][0]["quantity"] == 3
    rem = customer_client.delete(f"/api/v1/cart/items/{item_id}/")
    assert len(rem.data["items"]) == 0
