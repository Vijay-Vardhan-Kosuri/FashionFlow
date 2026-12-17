import pytest

@pytest.mark.django_db
def test_forgot_and_reset_password_flow(api_client, admin_user):
    req = api_client.post("/api/v1/auth/forgot-password/", {"email": admin_user.email})
    assert req.status_code == 200
    token = req.data["reset_token"]
    reset = api_client.post("/api/v1/auth/password-reset/", {
        "token": token, "new_password": "Reset@9999", "confirm_password": "Reset@9999",
    })
    assert reset.status_code == 200
    admin_user.refresh_from_db()
    assert admin_user.check_password("Reset@9999") is True
