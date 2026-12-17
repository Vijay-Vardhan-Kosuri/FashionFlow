from .models import Notification


def create_notification(*, user, title: str, message: str, event_type: str = "general", link: str = ""):
    if not user:
        return None
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        event_type=event_type,
        link=link,
    )
