import pytest

@pytest.mark.django_db
def test_customer_checkout_from_cart(customer_client, catalog, coupon, warehouses):
    customer_client.post("/api/v1/cart/items/", {"variant": catalog["variants"][0].id, "quantity": 2}, format="json")
    customer_client.post("/api/v1/cart/apply-coupon/", {"code": coupon.code}, format="json")
    res = customer_client.post("/api/v1/orders/", {"payment_method": "upi", "shipping_address": "Mumbai"}, format="json")
    assert res.status_code == 201
    assert res.data["coupon_code"] == "SAVE10"
    assert res.data["discount_amount"] == "300.00"
    assert len(customer_client.get("/api/v1/cart/").data["items"]) == 0
