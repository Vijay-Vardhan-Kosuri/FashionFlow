from django.db import transaction
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from apps.audit.services import log_audit
from apps.core.utils import generate_code
from apps.inventory.services import apply_stock_change
from apps.rbac.permissions import HasRBACPermission
from .models import PurchaseInvoice, PurchaseOrder, PurchaseOrderItem
from .serializers import PurchaseOrderSerializer


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = (
        PurchaseOrder.objects.select_related("supplier", "warehouse", "created_by", "approved_by")
        .prefetch_related("items__variant__product", "items__variant__size", "items__variant__color")
        .all()
    )
    serializer_class = PurchaseOrderSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "procurement.view",
        "retrieve": "procurement.view",
        "create": "procurement.create",
        "update": "procurement.create",
        "partial_update": "procurement.create",
        "destroy": "procurement.approve",
        "submit": "procurement.create",
        "approve": "procurement.approve",
        "reject": "procurement.approve",
        "receive": "procurement.receive",
        "cancel": "procurement.approve",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "supplier", "warehouse"]
    search_fields = ["po_number", "supplier__name", "notes"]
    ordering_fields = ["created_at", "total_amount", "expected_delivery"]

    def perform_create(self, serializer):
        po = serializer.save(
            po_number=generate_code("PO", 6),
            created_by=self.request.user,
            status="draft",
        )
        log_audit(
            action="create",
            module="procurement",
            user=self.request.user,
            record_type="PurchaseOrder",
            record_id=po.id,
            description=f"Created purchase order {po.po_number}",
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        po = self.get_object()
        if po.status != "draft":
            return Response({"error": True, "message": "Only draft POs can be submitted."}, status=400)
        po.status = "pending_approval"
        po.save(update_fields=["status", "updated_at"])
        return Response(PurchaseOrderSerializer(po).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        po = self.get_object()
        if po.status not in ("draft", "pending_approval"):
            return Response({"error": True, "message": "PO cannot be approved in its current state."}, status=400)
        po.status = "approved"
        po.approved_by = request.user
        po.approved_at = timezone.now()
        po.save(update_fields=["status", "approved_by", "approved_at", "updated_at"])
        PurchaseInvoice.objects.get_or_create(
            purchase_order=po,
            defaults={"invoice_number": generate_code("PINV", 6), "amount": po.total_amount},
        )
        log_audit(
            action="approve",
            module="procurement",
            user=request.user,
            record_type="PurchaseOrder",
            record_id=po.id,
            description=f"Approved PO {po.po_number}",
            request=request,
        )
        return Response(PurchaseOrderSerializer(po).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        po = self.get_object()
        if po.status not in ("draft", "pending_approval"):
            return Response({"error": True, "message": "PO cannot be rejected in its current state."}, status=400)
        po.status = "cancelled"
        po.save(update_fields=["status", "updated_at"])
        return Response(PurchaseOrderSerializer(po).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def receive(self, request, pk=None):
        po = self.get_object()
        if po.status not in ("approved", "ordered", "partially_received"):
            return Response({"error": True, "message": "PO must be approved before receiving stock."}, status=400)
        receipts = request.data.get("items")
        if not receipts:
            # Default: receive remaining ordered quantities for all items
            receipts = [
                {"item_id": item.id, "received_qty": max(0, item.ordered_qty - item.received_qty), "damaged_qty": 0}
                for item in po.items.all()
            ]
        for entry in receipts:
            item = po.items.filter(pk=entry.get("item_id")).first()
            if not item:
                continue
            qty_good = int(entry.get("received_qty", 0))
            qty_damaged = int(entry.get("damaged_qty", 0))
            if qty_good > 0:
                apply_stock_change(
                    warehouse=po.warehouse,
                    variant=item.variant,
                    quantity_delta=qty_good,
                    movement_type="in_purchase",
                    user=request.user,
                    reference_type="PurchaseOrder",
                    reference_id=po.po_number,
                    notes=f"Received from {po.supplier.name}",
                )
            item.received_qty += qty_good
            item.damaged_qty += qty_damaged
            item.save(update_fields=["received_qty", "damaged_qty"])

        all_items = list(PurchaseOrderItem.objects.filter(purchase_order=po))
        if all_items and all(i.received_qty + i.damaged_qty >= i.ordered_qty for i in all_items):
            po.status = "received"
            po.received_at = timezone.now()
        else:
            po.status = "partially_received"
        po.save(update_fields=["status", "received_at", "updated_at"])
        log_audit(
            action="update",
            module="procurement",
            user=request.user,
            record_type="PurchaseOrder",
            record_id=po.id,
            description=f"Received stock for PO {po.po_number} -> {po.status}",
            request=request,
        )
        return Response(PurchaseOrderSerializer(po).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        po = self.get_object()
        if po.status in ("received", "cancelled"):
            return Response({"error": True, "message": "Cannot cancel this PO."}, status=400)
        po.status = "cancelled"
        po.save(update_fields=["status", "updated_at"])
        return Response(PurchaseOrderSerializer(po).data)
