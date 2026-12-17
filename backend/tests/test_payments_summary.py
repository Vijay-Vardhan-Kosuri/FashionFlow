import pytest

@pytest.mark.django_db
def test_finance_summary_endpoint(admin_client, catalog, warehouses):
    c = admin_client.post("/api/v1/customers/", {"full_name": "F", "email": "f@test.local"}, format="json")
    admin_client.post("/api/v1/orders/", {"customer": c.data["id"], "items": [{"variant": catalog["variants"][0].id, "quantity": 1}]}, format="json")
    res = admin_client.get("/api/v1/payments/summary/")
    assert res.status_code == 200 and float(res.data["revenue"]) > 0
