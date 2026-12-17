import pytest

@pytest.mark.django_db
def test_validate_coupon_below_min_purchase(customer_client, coupon):
    res = customer_client.post("/api/v1/discounts/coupons/validate/", {"code": coupon.code, "order_amount": "100"}, format="json")
    assert res.status_code == 200 and res.data["valid"] is False
