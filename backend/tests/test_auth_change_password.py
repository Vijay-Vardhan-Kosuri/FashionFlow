import pytest

@pytest.mark.django_db
def test_change_password(admin_client, admin_user):
    res = admin_client.post("/api/v1/auth/change-password/", {
        "current_password": "Admin@123",
        "new_password": "NewPassword@456",
        "confirm_password": "NewPassword@456",
    })
    assert res.status_code == 200
    admin_user.refresh_from_db()
    assert admin_user.check_password("NewPassword@456") is True
