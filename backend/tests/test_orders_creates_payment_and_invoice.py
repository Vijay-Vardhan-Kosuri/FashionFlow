import pytest
from apps.payments.models import Invoice, Payment

@pytest.mark.django_db
def test_order_creates_payment_and_invoice(customer_client, catalog, warehouses):
    customer_client.post("/api/v1/cart/items/", {"variant": catalog["variants"][0].id, "quantity": 1}, format="json")
    res = customer_client.post("/api/v1/orders/", {"payment_method": "card", "mark_paid": True}, format="json")
    assert Payment.objects.filter(order_id=res.data["id"]).count() == 1
    assert Invoice.objects.filter(order_id=res.data["id"]).count() == 1
