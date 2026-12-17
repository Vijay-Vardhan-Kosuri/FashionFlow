from django.db import models
from apps.core.models import TimeStampedModel


class ShippingMethod(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=40, unique=True)
    carrier = models.CharField(max_length=100, default="BlueDart")
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=99)
    estimated_days = models.PositiveIntegerField(default=4)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "shipping_methods"


class Shipment(TimeStampedModel):
    STATUS_CHOICES = [
        ("pending", "Pending Dispatch"),
        ("dispatched", "Dispatched"),
        ("in_transit", "In Transit"),
        ("out_for_delivery", "Out for Delivery"),
        ("delivered", "Delivered"),
        ("failed", "Delivery Failed"),
    ]

    order = models.ForeignKey("orders.Order", on_delete=models.CASCADE, related_name="shipments")
    method = models.ForeignKey(ShippingMethod, on_delete=models.SET_NULL, null=True, blank=True)
    tracking_number = models.CharField(max_length=80, unique=True, db_index=True)
    carrier = models.CharField(max_length=100, default="BlueDart")
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default="pending", db_index=True)
    shipping_address = models.TextField(blank=True, default="")
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, default=0.5)
    dispatched_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "shipments"
        ordering = ["-created_at"]


class ShipmentTracking(models.Model):
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name="tracking_events")
    status = models.CharField(max_length=40)
    location = models.CharField(max_length=120, blank=True, default="")
    message = models.TextField(blank=True, default="")
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "shipment_tracking"
        ordering = ["-timestamp"]
