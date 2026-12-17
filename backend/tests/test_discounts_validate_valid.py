import pytest

@pytest.mark.django_db
def test_validate_valid_coupon(customer_client, coupon):
    res = customer_client.post("/api/v1/discounts/coupons/validate/", {"code": coupon.code, "order_amount": "1000"}, format="json")
    assert res.status_code == 200 and res.data["valid"] is True and res.data["discount_amount"] == "100.00"
