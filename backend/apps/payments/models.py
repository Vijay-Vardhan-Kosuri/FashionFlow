from decimal import Decimal
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class Payment(TimeStampedModel):
    METHOD_CHOICES = [
        ("cash", "Cash"),
        ("upi", "UPI"),
        ("card", "Card (Sandbox)"),
        ("bank_transfer", "Bank Transfer"),
        ("wallet", "Wallet"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("refunded", "Refunded"),
    ]

    order = models.ForeignKey("orders.Order", on_delete=models.CASCADE, related_name="payments")
    reference_id = models.CharField(max_length=80, unique=True, db_index=True)
    idempotency_key = models.CharField(max_length=100, unique=True, null=True, blank=True)
    method = models.CharField(max_length=30, choices=METHOD_CHOICES, default="upi")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True)
    gateway = models.CharField(max_length=50, default="sandbox")
    notes = models.TextField(blank=True, default="")
    reconciled = models.BooleanField(default=False)

    class Meta:
        db_table = "payments"
        ordering = ["-created_at"]


class Refund(TimeStampedModel):
    STATUS_CHOICES = [
        ("initiated", "Initiated"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name="refunds")
    refund_reference = models.CharField(max_length=80, unique=True, db_index=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reason = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="initiated", db_index=True)
    processed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        db_table = "refunds"
        ordering = ["-created_at"]


class Invoice(TimeStampedModel):
    order = models.OneToOneField("orders.Order", on_delete=models.CASCADE, related_name="invoice")
    invoice_number = models.CharField(max_length=60, unique=True, db_index=True)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "invoices"
        ordering = ["-issued_at"]


class SupplierPayment(TimeStampedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="payments")
    purchase_order = models.ForeignKey("procurement.PurchaseOrder", on_delete=models.SET_NULL, null=True, blank=True, related_name="supplier_payments")
    reference_id = models.CharField(max_length=80, unique=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    method = models.CharField(max_length=30, default="bank_transfer")
    status = models.CharField(max_length=20, default="completed")
    notes = models.TextField(blank=True, default="")
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "supplier_payments"
        ordering = ["-paid_at"]
