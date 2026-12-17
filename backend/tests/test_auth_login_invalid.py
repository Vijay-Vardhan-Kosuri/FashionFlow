import pytest

@pytest.mark.django_db
def test_login_invalid_credentials(api_client, admin_user):
    res = api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "WrongPassword"})
    assert res.status_code == 401
    admin_user.refresh_from_db()
    assert admin_user.failed_login_attempts == 1
