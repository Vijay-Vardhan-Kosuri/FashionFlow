import pytest

@pytest.mark.django_db
def test_store_crud(admin_client):
    res = admin_client.post("/api/v1/rbac/stores/", {"name": "Delhi Store", "code": "STR-DEL", "city": "Delhi"}, format="json")
    assert res.status_code == 201
    assert admin_client.get("/api/v1/rbac/stores/").status_code == 200
