import pytest

@pytest.mark.django_db
def test_admin_unlocks_locked_user(admin_client, make_user):
    u = make_user("locked@test.local", role_code="customer")
    for _ in range(5):
        u.register_failed_login()
    assert u.is_locked() is True
    res = admin_client.post(f"/api/v1/accounts/users/{u.id}/unlock/")
    assert res.status_code == 200
    u.refresh_from_db()
    assert u.is_locked() is False
