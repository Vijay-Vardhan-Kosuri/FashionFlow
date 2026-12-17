import pytest

@pytest.mark.django_db
def test_customer_crud(admin_client):
    res = admin_client.post("/api/v1/customers/", {"full_name": "Nisha Rao", "email": "nisha@test.local"}, format="json")
    assert res.status_code == 201
    assert admin_client.get("/api/v1/customers/").status_code == 200
