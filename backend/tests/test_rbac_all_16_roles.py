import pytest
from apps.rbac.constants import ROLE_DEFINITIONS
from apps.rbac.models import Role

@pytest.mark.django_db
def test_all_16_roles_seeded(seed_rbac):
    assert len(ROLE_DEFINITIONS) == 16
    assert Role.objects.count() == 16
