import pytest

@pytest.mark.django_db
def test_checkout_empty_cart_fails(customer_client, warehouses):
    res = customer_client.post("/api/v1/orders/", {"payment_method": "upi"}, format="json")
    assert res.status_code == 400
