from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.audit.services import log_audit
from apps.core.utils import generate_code
from apps.products.models import ProductVariant
from apps.rbac.permissions import HasRBACPermission
from apps.warehouses.models import Warehouse
from .models import Inventory, InventoryMovement, StockTransfer
from .serializers import (
    InventoryMovementSerializer,
    InventorySerializer,
    StockTransferSerializer,
)
from .services import apply_stock_change


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.select_related(
        "warehouse", "variant__product", "variant__size", "variant__color"
    ).all()
    serializer_class = InventorySerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "inventory.view",
        "retrieve": "inventory.view",
        "create": "inventory.adjust",
        "update": "inventory.adjust",
        "partial_update": "inventory.adjust",
        "destroy": "inventory.adjust",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["warehouse", "variant", "variant__product"]
    search_fields = ["variant__sku", "variant__product__name", "warehouse__name", "warehouse__code", "bin_location"]
    ordering_fields = ["quantity_on_hand", "reorder_level", "updated_at"]


class InventoryAdjustView(APIView):
    permission_classes = [HasRBACPermission]
    required_permission = "inventory.adjust"

    def post(self, request):
        warehouse_id = request.data.get("warehouse")
        variant_id = request.data.get("variant")
        try:
            quantity_delta = int(request.data.get("quantity_delta", 0))
        except (TypeError, ValueError):
            return Response({"error": True, "message": "quantity_delta must be an integer."}, status=400)
        movement_type = request.data.get("movement_type", "adjustment")
        notes = request.data.get("notes", "")

        if not warehouse_id or not variant_id or quantity_delta == 0:
            return Response(
                {"error": True, "message": "warehouse, variant, and non-zero quantity_delta are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        warehouse = Warehouse.objects.filter(pk=warehouse_id).first()
        variant = ProductVariant.objects.filter(pk=variant_id).first()
        if not warehouse or not variant:
            return Response({"error": True, "message": "Warehouse or variant not found."}, status=404)

        try:
            inv, movement = apply_stock_change(
                warehouse=warehouse,
                variant=variant,
                quantity_delta=quantity_delta,
                movement_type=movement_type,
                user=request.user,
                reference_type="manual_adjustment",
                notes=notes,
            )
        except DjangoValidationError as exc:
            return Response({"error": True, "message": str(exc.message)}, status=400)

        log_audit(
            action="adjust",
            module="inventory",
            user=request.user,
            record_type="Inventory",
            record_id=inv.id,
            description=f"Adjusted {variant.sku} at {warehouse.code} by {quantity_delta}",
            previous_value={"quantity": movement.quantity_before},
            new_value={"quantity": movement.quantity_after},
            request=request,
        )
        return Response(
            {"inventory": InventorySerializer(inv).data, "movement": InventoryMovementSerializer(movement).data}
        )


class InventoryMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InventoryMovement.objects.select_related(
        "warehouse", "variant__product", "performed_by"
    ).all()
    serializer_class = InventoryMovementSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "inventory.view"
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["warehouse", "variant", "movement_type"]
    search_fields = ["variant__sku", "reference_id", "notes"]
    ordering = ["-created_at"]


class StockTransferViewSet(viewsets.ModelViewSet):
    queryset = StockTransfer.objects.select_related(
        "source_warehouse", "destination_warehouse", "variant__product", "requested_by", "approved_by"
    ).all()
    serializer_class = StockTransferSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "inventory.view",
        "retrieve": "inventory.view",
        "create": "inventory.transfer",
        "approve": "inventory.approve_transfer",
        "reject": "inventory.approve_transfer",
        "dispatch_transfer": "inventory.transfer",
        "receive": "inventory.transfer",
        "cancel": "inventory.transfer",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "source_warehouse", "destination_warehouse"]
    search_fields = ["transfer_number", "variant__sku", "notes"]

    def perform_create(self, serializer):
        transfer = serializer.save(
            transfer_number=generate_code("TRF", 6),
            requested_by=self.request.user,
            status="pending",
        )
        log_audit(
            action="transfer",
            module="inventory",
            user=self.request.user,
            record_type="StockTransfer",
            record_id=transfer.id,
            description=f"Requested transfer {transfer.transfer_number}",
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        transfer = self.get_object()
        if transfer.status != "pending":
            return Response({"error": True, "message": "Only pending transfers can be approved."}, status=400)
        transfer.status = "approved"
        transfer.approved_by = request.user
        transfer.save(update_fields=["status", "approved_by", "updated_at"])
        return Response(StockTransferSerializer(transfer).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        transfer = self.get_object()
        if transfer.status != "pending":
            return Response({"error": True, "message": "Only pending transfers can be rejected."}, status=400)
        transfer.status = "rejected"
        transfer.approved_by = request.user
        transfer.save(update_fields=["status", "approved_by", "updated_at"])
        return Response(StockTransferSerializer(transfer).data)

    @action(detail=True, methods=["post"], url_path="dispatch")
    @transaction.atomic
    def dispatch_transfer(self, request, pk=None):
        transfer = self.get_object()
        if transfer.status != "approved":
            return Response({"error": True, "message": "Only approved transfers can be dispatched."}, status=400)
        try:
            apply_stock_change(
                warehouse=transfer.source_warehouse,
                variant=transfer.variant,
                quantity_delta=-transfer.quantity,
                movement_type="out_transfer",
                user=request.user,
                reference_type="StockTransfer",
                reference_id=transfer.transfer_number,
                notes=f"Dispatched to {transfer.destination_warehouse.code}",
            )
        except DjangoValidationError as exc:
            return Response({"error": True, "message": str(exc.message)}, status=400)
        transfer.status = "dispatched"
        transfer.dispatched_at = timezone.now()
        transfer.save(update_fields=["status", "dispatched_at", "updated_at"])
        return Response(StockTransferSerializer(transfer).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def receive(self, request, pk=None):
        transfer = self.get_object()
        if transfer.status != "dispatched":
            return Response({"error": True, "message": "Only dispatched transfers can be received."}, status=400)
        apply_stock_change(
            warehouse=transfer.destination_warehouse,
            variant=transfer.variant,
            quantity_delta=transfer.quantity,
            movement_type="in_transfer",
            user=request.user,
            reference_type="StockTransfer",
            reference_id=transfer.transfer_number,
            notes=f"Received from {transfer.source_warehouse.code}",
        )
        transfer.status = "received"
        transfer.received_at = timezone.now()
        transfer.save(update_fields=["status", "received_at", "updated_at"])
        return Response(StockTransferSerializer(transfer).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        transfer = self.get_object()
        if transfer.status not in ("pending", "approved"):
            return Response({"error": True, "message": "Cannot cancel a dispatched or completed transfer."}, status=400)
        transfer.status = "cancelled"
        transfer.save(update_fields=["status", "updated_at"])
        return Response(StockTransferSerializer(transfer).data)
