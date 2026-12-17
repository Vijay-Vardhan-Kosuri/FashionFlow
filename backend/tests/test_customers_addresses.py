import pytest

@pytest.mark.django_db
def test_customer_address_crud(admin_client):
    c = admin_client.post("/api/v1/customers/", {"full_name": "A", "email": "a@test.local"}, format="json")
    res = admin_client.post("/api/v1/customers/addresses/", {
        "customer": c.data["id"], "line1": "1 Main St", "city": "Pune", "state": "MH", "postal_code": "411001",
    }, format="json")
    assert res.status_code == 201
