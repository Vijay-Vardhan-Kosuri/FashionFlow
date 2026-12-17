import pytest

@pytest.mark.django_db
def test_cart_apply_valid_coupon(customer_client, catalog, coupon):
    customer_client.post("/api/v1/cart/items/", {"variant": catalog["variants"][0].id, "quantity": 1}, format="json")
    res = customer_client.post("/api/v1/cart/apply-coupon/", {"code": coupon.code}, format="json")
    assert res.status_code == 200
    assert res.data["discount_amount"] == "150.00"
