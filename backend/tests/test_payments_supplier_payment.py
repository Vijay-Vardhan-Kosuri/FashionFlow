import pytest

@pytest.mark.django_db
def test_supplier_payment_create(admin_client, supplier):
    res = admin_client.post("/api/v1/payments/supplier-payments/", {
        "supplier": supplier.id, "amount": "5000.00", "method": "bank_transfer",
    }, format="json")
    assert res.status_code == 201
