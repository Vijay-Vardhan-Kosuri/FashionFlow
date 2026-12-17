import pytest

@pytest.mark.django_db
def test_cart_clear(customer_client, catalog):
    customer_client.post("/api/v1/cart/items/", {"variant": catalog["variants"][0].id, "quantity": 1}, format="json")
    res = customer_client.post("/api/v1/cart/clear/")
    assert res.status_code == 200 and len(res.data["items"]) == 0
