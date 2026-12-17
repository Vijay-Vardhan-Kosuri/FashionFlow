from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    FinanceSummaryView,
    InvoiceViewSet,
    PaymentViewSet,
    RefundViewSet,
    SupplierPaymentViewSet,
)

router = DefaultRouter()
router.register("refunds", RefundViewSet, basename="refund")
router.register("invoices", InvoiceViewSet, basename="invoice")
router.register("supplier-payments", SupplierPaymentViewSet, basename="supplier-payment")
router.register("", PaymentViewSet, basename="payment")

urlpatterns = [
    path("summary/", FinanceSummaryView.as_view(), name="finance-summary"),
    path("", include(router.urls)),
]
