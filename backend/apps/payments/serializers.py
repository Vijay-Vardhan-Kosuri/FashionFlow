from rest_framework import serializers
from .models import Invoice, Payment, Refund, SupplierPayment


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    customer_name = serializers.CharField(source="order.customer.full_name", read_only=True)

    class Meta:
        model = Payment
        fields = "__all__"
        read_only_fields = ["reference_id"]


class RefundSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="payment.order.order_number", read_only=True)

    class Meta:
        model = Refund
        fields = "__all__"
        read_only_fields = ["refund_reference", "processed_by"]


class InvoiceSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    customer_name = serializers.CharField(source="order.customer.full_name", read_only=True)

    class Meta:
        model = Invoice
        fields = "__all__"


class SupplierPaymentSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    po_number = serializers.CharField(source="purchase_order.po_number", read_only=True, default=None)

    class Meta:
        model = SupplierPayment
        fields = "__all__"
        read_only_fields = ["reference_id"]
