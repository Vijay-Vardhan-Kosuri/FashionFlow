import pytest
from apps.payments.models import Payment

@pytest.mark.django_db
def test_reconcile_payment(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "R", "email": "r@test.local"}, format="json")
    admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    p = Payment.objects.first()
    res = admin_client.post(f"/api/v1/payments/{p.id}/reconcile/")
    assert res.status_code == 200 and res.data["reconciled"] is True
