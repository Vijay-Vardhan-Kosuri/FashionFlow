from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=160)
    message = models.TextField()
    event_type = models.CharField(max_length=60, default="general", db_index=True)
    link = models.CharField(max_length=255, blank=True, default="")
    is_read = models.BooleanField(default=False, db_index=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]


class NotificationPreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preferences")
    email_orders = models.BooleanField(default=True)
    email_inventory_alerts = models.BooleanField(default=True)
    email_promotions = models.BooleanField(default=False)
    in_app_enabled = models.BooleanField(default=True)

    class Meta:
        db_table = "notification_preferences"
