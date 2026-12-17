from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from apps.rbac.permissions import HasRBACPermission
from .models import Warehouse, WarehouseUser
from .serializers import WarehouseSerializer, WarehouseUserSerializer


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.select_related("store", "manager").prefetch_related("inventory_items").all()
    serializer_class = WarehouseSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "warehouses.view",
        "retrieve": "warehouses.view",
        "create": "warehouses.manage",
        "update": "warehouses.manage",
        "partial_update": "warehouses.manage",
        "destroy": "warehouses.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["is_active", "city", "store"]
    search_fields = ["name", "code", "city"]


class WarehouseUserViewSet(viewsets.ModelViewSet):
    queryset = WarehouseUser.objects.select_related("warehouse", "user").all()
    serializer_class = WarehouseUserSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "warehouses.manage"
    filterset_fields = ["warehouse", "user"]
