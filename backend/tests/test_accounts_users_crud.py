import pytest

@pytest.mark.django_db
def test_admin_creates_user_and_toggles_active(admin_client, seed_rbac):
    res = admin_client.post("/api/v1/accounts/users/", {
        "email": "staff@test.local", "first_name": "S", "last_name": "T",
        "user_type": "employee", "password": "Password@123", "role_codes": ["warehouse_staff"],
    }, format="json")
    assert res.status_code == 201
    uid = res.data["id"]
    tog = admin_client.post(f"/api/v1/accounts/users/{uid}/toggle-active/")
    assert tog.status_code == 200 and tog.data["is_active"] is False
