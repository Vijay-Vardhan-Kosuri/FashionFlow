from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Inventory(TimeStampedModel):
    warehouse = models.ForeignKey("warehouses.Warehouse", on_delete=models.CASCADE, related_name="inventory_items")
    variant = models.ForeignKey("products.ProductVariant", on_delete=models.CASCADE, related_name="inventory_items")
    quantity_on_hand = models.IntegerField(default=0)
    quantity_reserved = models.IntegerField(default=0)
    quantity_damaged = models.IntegerField(default=0)
    quantity_lost = models.IntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=10)
    bin_location = models.CharField(max_length=50, blank=True, default="")

    class Meta:
        db_table = "inventory"
        unique_together = ("warehouse", "variant")
        ordering = ["warehouse", "variant"]

    @property
    def quantity_available(self):
        return max(0, self.quantity_on_hand - self.quantity_reserved)

    @property
    def is_low_stock(self):
        return 0 < self.quantity_available <= self.reorder_level

    @property
    def is_out_of_stock(self):
        return self.quantity_available <= 0

    def __str__(self):
        return f"{self.warehouse.code} | {self.variant.sku}: {self.quantity_on_hand}"


class InventoryBatch(TimeStampedModel):
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=60, db_index=True)
    quantity = models.IntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    manufactured_date = models.DateField(null=True, blank=True)
    received_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "inventory_batches"
        unique_together = ("inventory", "batch_number")


class InventoryMovement(models.Model):
    MOVEMENT_TYPES = [
        ("in_purchase", "Purchase Receipt"),
        ("in_return", "Customer Return"),
        ("in_transfer", "Transfer In"),
        ("out_sale", "Customer Sale"),
        ("out_transfer", "Transfer Out"),
        ("adjustment", "Manual Adjustment"),
        ("damaged", "Damaged Stock"),
        ("lost", "Lost Stock"),
    ]

    warehouse = models.ForeignKey("warehouses.Warehouse", on_delete=models.CASCADE, related_name="movements")
    variant = models.ForeignKey("products.ProductVariant", on_delete=models.CASCADE, related_name="movements")
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES, db_index=True)
    quantity_delta = models.IntegerField()
    quantity_before = models.IntegerField()
    quantity_after = models.IntegerField()
    reference_type = models.CharField(max_length=50, blank=True, default="")
    reference_id = models.CharField(max_length=50, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "inventory_movements"
        ordering = ["-created_at"]


class StockTransfer(TimeStampedModel):
    STATUS_CHOICES = [
        ("pending", "Pending Approval"),
        ("approved", "Approved"),
        ("dispatched", "Dispatched"),
        ("received", "Received"),
        ("rejected", "Rejected"),
        ("cancelled", "Cancelled"),
    ]

    transfer_number = models.CharField(max_length=50, unique=True, db_index=True)
    source_warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="outgoing_transfers"
    )
    destination_warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="incoming_transfers"
    )
    variant = models.ForeignKey("products.ProductVariant", on_delete=models.PROTECT, related_name="stock_transfers")
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True)
    notes = models.TextField(blank=True, default="")
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="requested_transfers"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_transfers"
    )
    dispatched_at = models.DateTimeField(null=True, blank=True)
    received_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "stock_transfers"
        ordering = ["-created_at"]
