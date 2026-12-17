from rest_framework import serializers
from .models import Warehouse, WarehouseUser


class WarehouseUserSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = WarehouseUser
        fields = ["id", "warehouse", "user", "user_email", "user_name", "role_title", "assigned_at"]

    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.email


class WarehouseSerializer(serializers.ModelSerializer):
    manager_email = serializers.EmailField(source="manager.email", read_only=True, default=None)
    store_name = serializers.CharField(source="store.name", read_only=True, default=None)
    total_units = serializers.SerializerMethodField()
    utilization_percent = serializers.SerializerMethodField()

    class Meta:
        model = Warehouse
        fields = [
            "id",
            "name",
            "code",
            "store",
            "store_name",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
            "capacity_units",
            "manager",
            "manager_email",
            "is_active",
            "total_units",
            "utilization_percent",
            "created_at",
            "updated_at",
        ]

    def get_total_units(self, obj):
        return sum(i.quantity_on_hand for i in obj.inventory_items.all())

    def get_utilization_percent(self, obj):
        if not obj.capacity_units:
            return 0
        total = self.get_total_units(obj)
        return round((total / obj.capacity_units) * 100, 1)
