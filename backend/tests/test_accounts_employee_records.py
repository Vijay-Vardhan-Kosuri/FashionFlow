import pytest

@pytest.mark.django_db
def test_create_employee_record(admin_client, make_user, store):
    u = make_user("emp@test.local", role_code="sales_manager", user_type="employee")
    res = admin_client.post("/api/v1/accounts/employees/", {
        "user": u.id, "employee_code": "EMP-9001", "department": "Sales", "store": store.id,
    }, format="json")
    assert res.status_code == 201
