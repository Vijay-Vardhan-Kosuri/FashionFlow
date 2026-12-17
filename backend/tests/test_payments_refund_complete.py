import pytest
from apps.payments.models import Payment

@pytest.mark.django_db
def test_create_and_complete_refund(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "RF", "email": "rf@test.local"}, format="json")
    admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    p = Payment.objects.first()
    rf = admin_client.post("/api/v1/payments/refunds/", {"payment": p.id, "amount": str(p.amount), "reason": "Damaged"}, format="json")
    assert rf.status_code == 201
    comp = admin_client.post(f"/api/v1/payments/refunds/{rf.data['id']}/complete/")
    assert comp.status_code == 200 and comp.data["status"] == "completed"
