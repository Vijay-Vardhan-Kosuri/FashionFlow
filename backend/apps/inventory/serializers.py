from rest_framework import serializers
from .models import Inventory, InventoryBatch, InventoryMovement, StockTransfer


class InventorySerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    warehouse_code = serializers.CharField(source="warehouse.code", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)
    size_name = serializers.CharField(source="variant.size.name", read_only=True)
    color_name = serializers.CharField(source="variant.color.name", read_only=True)
    unit_price = serializers.DecimalField(source="variant.price", max_digits=12, decimal_places=2, read_only=True)
    quantity_available = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Inventory
        fields = [
            "id",
            "warehouse",
            "warehouse_name",
            "warehouse_code",
            "variant",
            "product_name",
            "variant_sku",
            "size_name",
            "color_name",
            "unit_price",
            "quantity_on_hand",
            "quantity_reserved",
            "quantity_available",
            "quantity_damaged",
            "quantity_lost",
            "reorder_level",
            "bin_location",
            "is_low_stock",
            "is_out_of_stock",
            "updated_at",
        ]


class InventoryBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryBatch
        fields = "__all__"


class InventoryMovementSerializer(serializers.ModelSerializer):
    warehouse_code = serializers.CharField(source="warehouse.code", read_only=True)
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    performed_by_email = serializers.EmailField(source="performed_by.email", read_only=True, default=None)

    class Meta:
        model = InventoryMovement
        fields = "__all__"


class StockTransferSerializer(serializers.ModelSerializer):
    source_warehouse_name = serializers.CharField(source="source_warehouse.name", read_only=True)
    destination_warehouse_name = serializers.CharField(source="destination_warehouse.name", read_only=True)
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    requested_by_email = serializers.EmailField(source="requested_by.email", read_only=True, default=None)

    class Meta:
        model = StockTransfer
        fields = "__all__"
        read_only_fields = ["transfer_number", "status", "requested_by", "approved_by", "dispatched_at", "received_at"]

    def validate(self, attrs):
        if attrs["source_warehouse"] == attrs["destination_warehouse"]:
            raise serializers.ValidationError("Source and destination warehouses must be different.")
        return attrs
