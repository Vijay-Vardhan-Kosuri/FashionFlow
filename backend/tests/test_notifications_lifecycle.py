import pytest
from apps.notifications.services import create_notification

@pytest.mark.django_db
def test_notifications_mark_read(admin_client, admin_user):
    n = create_notification(user=admin_user, title="Alert", message="Low stock", event_type="stock")
    assert admin_client.get("/api/v1/notifications/unread-count/").data["unread_count"] == 1
    admin_client.post(f"/api/v1/notifications/{n.id}/mark-read/")
    assert admin_client.get("/api/v1/notifications/unread-count/").data["unread_count"] == 0
