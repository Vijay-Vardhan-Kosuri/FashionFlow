from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class ReturnRequest(TimeStampedModel):
    STATUS_CHOICES = [
        ("requested", "Requested"),
        ("under_review", "Under Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("pickup_scheduled", "Pickup Scheduled"),
        ("in_transit", "In Transit"),
        ("received", "Received"),
        ("inspection_pending", "Inspection Pending"),
        ("refund_initiated", "Refund Initiated"),
        ("refunded", "Refunded"),
        ("exchange_processed", "Exchange Processed"),
        ("closed", "Closed"),
    ]
    RETURN_TYPE_CHOICES = [
        ("refund", "Refund"),
        ("exchange", "Exchange"),
    ]

    return_number = models.CharField(max_length=50, unique=True, db_index=True)
    order = models.ForeignKey("orders.Order", on_delete=models.PROTECT, related_name="returns")
    customer = models.ForeignKey("customers.Customer", on_delete=models.PROTECT, related_name="returns")
    return_type = models.CharField(max_length=20, choices=RETURN_TYPE_CHOICES, default="refund")
    reason = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default="requested", db_index=True)
    inspection_notes = models.TextField(blank=True, default="")
    restock_approved = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_returns"
    )
    refund_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        db_table = "returns"
        ordering = ["-created_at"]


class ReturnItem(models.Model):
    return_request = models.ForeignKey(ReturnRequest, on_delete=models.CASCADE, related_name="items")
    order_item = models.ForeignKey("orders.OrderItem", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    condition = models.CharField(max_length=60, default="pending_inspection")

    class Meta:
        db_table = "return_items"


class Exchange(TimeStampedModel):
    return_request = models.OneToOneField(ReturnRequest, on_delete=models.CASCADE, related_name="exchange")
    new_variant = models.ForeignKey("products.ProductVariant", on_delete=models.PROTECT)
    status = models.CharField(max_length=30, default="pending")

    class Meta:
        db_table = "exchanges"
