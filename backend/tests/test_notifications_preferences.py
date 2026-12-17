import pytest

@pytest.mark.django_db
def test_notification_preferences_patch(admin_client):
    res = admin_client.patch("/api/v1/notifications/preferences/", {"email_promotions": True}, format="json")
    assert res.status_code == 200 and res.data["email_promotions"] is True
