import pytest

@pytest.mark.django_db
def test_supplier_crud(admin_client):
    res = admin_client.post("/api/v1/suppliers/", {"name": "Denim Mills", "code": "SUP-DM", "email": "d@test.local"}, format="json")
    assert res.status_code == 201
    assert admin_client.get("/api/v1/suppliers/").status_code == 200
