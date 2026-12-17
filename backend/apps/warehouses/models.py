from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Warehouse(TimeStampedModel):
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, unique=True, db_index=True)
    store = models.ForeignKey("rbac.Store", on_delete=models.SET_NULL, null=True, blank=True, related_name="warehouses")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    state = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, default="India")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    capacity_units = models.PositiveIntegerField(default=10000)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_warehouses",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "warehouses"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class WarehouseUser(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="assigned_users")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="warehouse_assignments")
    role_title = models.CharField(max_length=80, default="Staff")
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "warehouse_users"
        unique_together = ("warehouse", "user")
