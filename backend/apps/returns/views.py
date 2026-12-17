from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from apps.audit.services import log_audit
from apps.core.utils import generate_code
from apps.inventory.services import apply_stock_change
from apps.notifications.services import create_notification
from apps.orders.models import Order, OrderItem
from apps.payments.models import Refund
from .models import Exchange, ReturnItem, ReturnRequest
from .serializers import ReturnRequestSerializer


class ReturnRequestViewSet(viewsets.ModelViewSet):
    queryset = (
        ReturnRequest.objects.select_related("order", "customer", "reviewed_by")
        .prefetch_related("items__order_item")
        .all()
    )
    serializer_class = ReturnRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["status", "return_type", "order"]
    search_fields = ["return_number", "order__order_number", "customer__full_name", "reason"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.has_rbac_permission("returns.view"):
            return qs
        return qs.filter(order__user=self.request.user)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        order_id = request.data.get("order")
        order = Order.objects.filter(pk=order_id).select_related("customer").first()
        if not order:
            return Response({"error": True, "message": "Order not found."}, status=404)
        ret = ReturnRequest.objects.create(
            return_number=generate_code("RET", 6),
            order=order,
            customer=order.customer,
            return_type=request.data.get("return_type", "refund"),
            reason=request.data.get("reason", "Size/fit issue"),
            description=request.data.get("description", ""),
            refund_amount=request.data.get("refund_amount") or order.total_amount,
            status="requested",
        )
        for entry in request.data.get("items", []):
            oi = OrderItem.objects.filter(pk=entry.get("order_item"), order=order).first()
            if oi:
                ReturnItem.objects.create(
                    return_request=ret,
                    order_item=oi,
                    quantity=min(int(entry.get("quantity", 1)), oi.quantity),
                )
        if request.data.get("exchange_variant"):
            Exchange.objects.create(return_request=ret, new_variant_id=request.data["exchange_variant"])
        log_audit(
            action="create",
            module="returns",
            user=request.user,
            record_type="ReturnRequest",
            record_id=ret.id,
            description=f"Return request {ret.return_number} submitted for {order.order_number}",
            request=request,
        )
        return Response(ReturnRequestSerializer(ret).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        if not request.user.has_rbac_permission("returns.approve"):
            return Response({"error": True, "message": "Permission denied."}, status=403)
        ret = self.get_object()
        ret.status = "approved"
        ret.reviewed_by = request.user
        ret.save(update_fields=["status", "reviewed_by", "updated_at"])
        if ret.order.user:
            create_notification(
                user=ret.order.user,
                title=f"Return {ret.return_number} approved",
                message="Your return request has been approved. Pickup will be scheduled shortly.",
                event_type="return_approved",
                link="/returns",
            )
        return Response(ReturnRequestSerializer(ret).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        if not request.user.has_rbac_permission("returns.approve"):
            return Response({"error": True, "message": "Permission denied."}, status=403)
        ret = self.get_object()
        ret.status = "rejected"
        ret.reviewed_by = request.user
        ret.inspection_notes = request.data.get("reason", "")
        ret.save(update_fields=["status", "reviewed_by", "inspection_notes", "updated_at"])
        return Response(ReturnRequestSerializer(ret).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def inspect(self, request, pk=None):
        if not request.user.has_rbac_permission("returns.inspect"):
            return Response({"error": True, "message": "Permission denied."}, status=403)
        ret = self.get_object()
        restock = bool(request.data.get("restock", True))
        ret.restock_approved = restock
        ret.inspection_notes = request.data.get("notes", "Inspected at warehouse")
        ret.status = "refund_initiated" if ret.return_type == "refund" else "exchange_processed"
        ret.save()
        if restock and ret.order.warehouse:
            for ri in ret.items.select_related("order_item__variant").all():
                apply_stock_change(
                    warehouse=ret.order.warehouse,
                    variant=ri.order_item.variant,
                    quantity_delta=ri.quantity,
                    movement_type="in_return",
                    user=request.user,
                    reference_type="ReturnRequest",
                    reference_id=ret.return_number,
                    notes="Returned item passed inspection",
                )
        return Response(ReturnRequestSerializer(ret).data)

    @action(detail=True, methods=["post"], url_path="complete-refund")
    @transaction.atomic
    def complete_refund(self, request, pk=None):
        if not request.user.has_rbac_permission("payments.manage"):
            return Response({"error": True, "message": "Permission denied."}, status=403)
        ret = self.get_object()
        if ret.status == "refunded":
            return Response({"error": True, "message": "Return has already been refunded."}, status=400)
        payment = ret.order.payments.filter(status="completed").first()
        if payment:
            Refund.objects.create(
                payment=payment,
                refund_reference=generate_code("REF", 8),
                amount=ret.refund_amount or payment.amount,
                reason=ret.reason,
                status="completed",
                processed_by=request.user,
            )
            payment.status = "refunded"
            payment.save(update_fields=["status", "updated_at"])
        ret.status = "refunded"
        ret.save(update_fields=["status", "updated_at"])
        ret.order.status = "returned"
        ret.order.payment_status = "refunded"
        ret.order.save(update_fields=["status", "payment_status", "updated_at"])
        if ret.order.user:
            create_notification(
                user=ret.order.user,
                title=f"Refund completed for {ret.return_number}",
                message=f"Refund of {ret.refund_amount} has been processed.",
                event_type="refund_completed",
                link="/returns",
            )
        return Response(ReturnRequestSerializer(ret).data)
