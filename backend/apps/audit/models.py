from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ("login", "Login"),
        ("login_failed", "Failed Login"),
        ("logout", "Logout"),
        ("create", "Create"),
        ("update", "Update"),
        ("delete", "Delete"),
        ("approve", "Approve"),
        ("reject", "Reject"),
        ("cancel", "Cancel"),
        ("adjust", "Adjust"),
        ("transfer", "Transfer"),
        ("role_change", "Role Change"),
        ("permission_change", "Permission Change"),
        ("unauthorized", "Unauthorized Attempt"),
        ("export", "Export"),
        ("setting_change", "Setting Change"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=40, choices=ACTION_CHOICES, db_index=True)
    module = models.CharField(max_length=80, db_index=True)
    record_type = models.CharField(max_length=80, blank=True, default="")
    record_id = models.CharField(max_length=80, blank=True, default="")
    description = models.TextField(blank=True, default="")
    previous_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True, default="")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "audit_logs"
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["module", "action"]),
            models.Index(fields=["record_type", "record_id"]),
        ]

    def __str__(self):
        return f"[{self.module}] {self.action} by {self.user_id or 'system'}"
