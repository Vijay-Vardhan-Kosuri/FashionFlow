import pytest

@pytest.mark.django_db
def test_verify_email_token(api_client, seed_rbac):
    reg = api_client.post("/api/v1/auth/register/", {
        "email": "ver@test.local", "first_name": "V", "last_name": "U",
        "password": "Password@123", "password_confirm": "Password@123",
    })
    res = api_client.post("/api/v1/auth/verify-email/", {"token": reg.data["verification_token"]})
    assert res.status_code == 200
