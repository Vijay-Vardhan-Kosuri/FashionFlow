import pytest

@pytest.mark.django_db
def test_create_and_delete_custom_role(admin_client, seed_rbac):
    res = admin_client.post("/api/v1/rbac/roles/", {
        "code": "auditor_custom", "name": "External Auditor",
        "permission_codes": ["reports.view", "audit.view"],
    }, format="json")
    assert res.status_code == 201
    rid = res.data["id"]
    assert admin_client.delete(f"/api/v1/rbac/roles/{rid}/").status_code == 204
