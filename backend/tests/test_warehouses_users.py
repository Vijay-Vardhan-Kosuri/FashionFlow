import pytest

@pytest.mark.django_db
def test_assign_user_to_warehouse(admin_client, warehouses, make_user):
    w1, _ = warehouses
    u = make_user("wh@test.local", role_code="warehouse_staff", user_type="warehouse")
    res = admin_client.post("/api/v1/warehouses/users/", {"warehouse": w1.id, "user": u.id, "role_title": "Picker"}, format="json")
    assert res.status_code == 201
