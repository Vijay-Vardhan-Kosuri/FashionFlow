import pytest

@pytest.mark.django_db
def test_register_password_mismatch_rejected(api_client, seed_rbac):
    res = api_client.post("/api/v1/auth/register/", {
        "email": "bad@test.local", "first_name": "A", "last_name": "B",
        "password": "Password@123", "password_confirm": "Different@123",
    })
    assert res.status_code == 400
