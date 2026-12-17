from django.db.models import Sum
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.audit.services import log_audit
from apps.core.utils import generate_code
from apps.rbac.permissions import HasRBACPermission
from .models import Invoice, Payment, Refund, SupplierPayment
from .serializers import InvoiceSerializer, PaymentSerializer, RefundSerializer, SupplierPaymentSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related("order__customer").all()
    serializer_class = PaymentSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "payments.view",
        "retrieve": "payments.view",
        "create": "payments.manage",
        "reconcile": "payments.manage",
        "update": "payments.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["method", "status", "reconciled"]
    search_fields = ["reference_id", "order__order_number"]

    def perform_create(self, serializer):
        payment = serializer.save(reference_id=generate_code("TXN", 8))
        if payment.status == "completed":
            payment.order.payment_status = "paid"
            payment.order.save(update_fields=["payment_status", "updated_at"])

    @action(detail=True, methods=["post"])
    def reconcile(self, request, pk=None):
        payment = self.get_object()
        payment.reconciled = True
        payment.save(update_fields=["reconciled", "updated_at"])
        return Response(PaymentSerializer(payment).data)


class RefundViewSet(viewsets.ModelViewSet):
    queryset = Refund.objects.select_related("payment__order", "processed_by").all()
    serializer_class = RefundSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "payments.view",
        "retrieve": "payments.view",
        "create": "payments.manage",
        "complete": "payments.manage",
    }

    def perform_create(self, serializer):
        payment = serializer.validated_data["payment"]
        refund = serializer.save(refund_reference=generate_code("REF", 8), processed_by=self.request.user)
        log_audit(
            action="create",
            module="payments",
            user=self.request.user,
            record_type="Refund",
            record_id=refund.id,
            description=f"Initiated refund {refund.refund_reference} for {payment.reference_id}",
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        refund = self.get_object()
        if refund.status == "completed":
            return Response({"error": True, "message": "Refund is already completed."}, status=400)
        refund.status = "completed"
        refund.save(update_fields=["status", "updated_at"])
        refund.payment.status = "refunded"
        refund.payment.save(update_fields=["status", "updated_at"])
        refund.payment.order.payment_status = "refunded"
        refund.payment.order.save(update_fields=["payment_status", "updated_at"])
        return Response(RefundSerializer(refund).data)


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Invoice.objects.select_related("order__customer").all()
    serializer_class = InvoiceSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "payments.view"
    search_fields = ["invoice_number", "order__order_number"]


class SupplierPaymentViewSet(viewsets.ModelViewSet):
    queryset = SupplierPayment.objects.select_related("supplier", "purchase_order").all()
    serializer_class = SupplierPaymentSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "finance.view",
        "retrieve": "finance.view",
        "create": "payments.manage",
    }

    def perform_create(self, serializer):
        serializer.save(reference_id=generate_code("SPAY", 8))


class FinanceSummaryView(APIView):
    permission_classes = [HasRBACPermission]
    required_permission = "finance.view"

    def get(self, request):
        revenue = Payment.objects.filter(status="completed").aggregate(s=Sum("amount"))["s"] or 0
        refunds = Refund.objects.filter(status="completed").aggregate(s=Sum("amount"))["s"] or 0
        expenses = SupplierPayment.objects.aggregate(s=Sum("amount"))["s"] or 0
        pending_payments = Payment.objects.filter(status="pending").aggregate(s=Sum("amount"))["s"] or 0
        net_profit = revenue - refunds - expenses
        return Response({
            "revenue": str(revenue),
            "refunds": str(refunds),
            "expenses": str(expenses),
            "pending_payments": str(pending_payments),
            "net_profit": str(net_profit),
            "transaction_count": Payment.objects.count(),
            "invoice_count": Invoice.objects.count(),
        })
