import pytest
from apps.customers.models import Customer

@pytest.mark.django_db
def test_order_awards_loyalty_points(customer_client, customer_user, catalog, warehouses):
    customer_client.post("/api/v1/cart/items/", {"variant": catalog["variants"][0].id, "quantity": 1}, format="json")
    customer_client.post("/api/v1/orders/", {"payment_method": "upi"}, format="json")
    cust = Customer.objects.get(user=customer_user)
    assert cust.loyalty_points > 0
