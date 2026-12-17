from rest_framework import serializers
from .models import Exchange, ReturnItem, ReturnRequest


class ReturnItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="order_item.product_name", read_only=True)
    sku = serializers.CharField(source="order_item.sku", read_only=True)

    class Meta:
        model = ReturnItem
        fields = ["id", "order_item", "product_name", "sku", "quantity", "condition"]


class ExchangeSerializer(serializers.ModelSerializer):
    new_variant_sku = serializers.CharField(source="new_variant.sku", read_only=True)

    class Meta:
        model = Exchange
        fields = "__all__"


class ReturnRequestSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    items = ReturnItemSerializer(many=True, read_only=True)
    exchange = ExchangeSerializer(read_only=True)

    class Meta:
        model = ReturnRequest
        fields = "__all__"
        read_only_fields = ["return_number", "status", "reviewed_by", "customer"]
