import pytest
from apps.accounts.models import ApplicationSetting

@pytest.mark.django_db
def test_non_admin_sees_only_public_settings(admin_client, customer_client):
    ApplicationSetting.objects.create(key="pub_key", value={"a": 1}, is_public=True)
    ApplicationSetting.objects.create(key="sec_key", value={"b": 2}, is_public=False)
    assert len(admin_client.get("/api/v1/accounts/settings/").data["results"]) == 2
    assert len(customer_client.get("/api/v1/accounts/settings/").data["results"]) == 1
