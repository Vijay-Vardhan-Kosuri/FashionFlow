import pytest
from apps.rbac.models import Role

@pytest.mark.django_db
def test_super_admin_cannot_be_restricted_or_deleted(admin_client, seed_rbac):
    sa = Role.objects.get(code="super_admin")
    res_del = admin_client.delete(f"/api/v1/rbac/roles/{sa.id}/")
    assert res_del.status_code == 400
    res_perm = admin_client.post(f"/api/v1/rbac/roles/{sa.id}/set-permissions/", {"permission_codes": []}, format="json")
    assert res_perm.status_code == 400
