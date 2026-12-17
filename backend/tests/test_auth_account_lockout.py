import pytest

@pytest.mark.django_db
def test_account_locks_after_five_failures(api_client, admin_user):
    for _ in range(5):
        api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "WrongPassword"})
    admin_user.refresh_from_db()
    assert admin_user.is_locked() is True
    res = api_client.post("/api/v1/auth/login/", {"email": admin_user.email, "password": "Admin@123"})
    assert res.status_code == 400
