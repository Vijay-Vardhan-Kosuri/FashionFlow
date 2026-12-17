from rest_framework import serializers
from .models import PurchaseInvoice, PurchaseOrder, PurchaseOrderItem


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    size_name = serializers.CharField(source="variant.size.name", read_only=True)
    color_name = serializers.CharField(source="variant.color.name", read_only=True)

    class Meta:
        model = PurchaseOrderItem
        fields = [
            "id",
            "variant",
            "variant_sku",
            "product_name",
            "size_name",
            "color_name",
            "ordered_qty",
            "received_qty",
            "damaged_qty",
            "unit_cost",
            "line_total",
        ]
        read_only_fields = ["received_qty", "damaged_qty", "line_total"]


class PurchaseInvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseInvoice
        fields = "__all__"


class PurchaseOrderSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True, default=None)
    approved_by_email = serializers.EmailField(source="approved_by.email", read_only=True, default=None)
    items = PurchaseOrderItemSerializer(many=True, required=False)
    invoice = PurchaseInvoiceSerializer(read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = [
            "id",
            "po_number",
            "supplier",
            "supplier_name",
            "warehouse",
            "warehouse_name",
            "status",
            "subtotal",
            "tax_amount",
            "total_amount",
            "tax_rate",
            "expected_delivery",
            "notes",
            "created_by",
            "created_by_email",
            "approved_by",
            "approved_by_email",
            "approved_at",
            "received_at",
            "items",
            "invoice",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["po_number", "status", "subtotal", "tax_amount", "total_amount", "created_by", "approved_by", "approved_at", "received_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        po = PurchaseOrder.objects.create(**validated_data)
        for item_data in items_data:
            PurchaseOrderItem.objects.create(purchase_order=po, **item_data)
        po.recalculate_totals()
        return po
