import pytest
from apps.notifications.services import create_notification

@pytest.mark.django_db
def test_notifications_mark_all_read(admin_client, admin_user):
    create_notification(user=admin_user, title="A", message="1")
    create_notification(user=admin_user, title="B", message="2")
    assert admin_client.post("/api/v1/notifications/mark-all-read/").status_code == 200
    assert admin_client.get("/api/v1/notifications/unread-count/").data["unread_count"] == 0
