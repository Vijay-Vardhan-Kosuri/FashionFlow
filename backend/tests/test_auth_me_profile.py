import pytest

@pytest.mark.django_db
def test_me_get_and_patch(admin_client, admin_user):
    res = admin_client.get("/api/v1/auth/me/")
    assert res.status_code == 200
    assert res.data["email"] == admin_user.email
    upd = admin_client.patch("/api/v1/auth/me/", {"first_name": "UpdatedName"}, format="json")
    assert upd.status_code == 200
    assert upd.data["first_name"] == "UpdatedName"
