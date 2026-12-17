import pytest

@pytest.mark.django_db
def test_register_customer(api_client, seed_rbac):
    res = api_client.post("/api/v1/auth/register/", {
        "email": "newcust@test.local",
        "first_name": "Riya",
        "last_name": "Sen",
        "password": "Password@123",
        "password_confirm": "Password@123",
    })
    assert res.status_code == 201
    assert "access" in res.data and "refresh" in res.data
    assert res.data["user"]["email"] == "newcust@test.local"
