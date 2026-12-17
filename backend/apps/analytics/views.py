from decimal import Decimal
from django.db.models import Count, F, Sum
from django.db.models.functions import TruncDate
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.authentication.models import User
from apps.customers.models import Customer
from apps.inventory.models import Inventory, StockTransfer
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment, Refund, SupplierPayment
from apps.procurement.models import PurchaseOrder
from apps.products.models import Product, ProductVariant
from apps.rbac.permissions import HasRBACPermission
from apps.returns.models import ReturnRequest
from apps.suppliers.models import Supplier
from apps.warehouses.models import Warehouse


class DashboardOverviewView(APIView):
    permission_classes = [HasRBACPermission]
    required_permission = "dashboard.view"

    def get(self, request):
        total_revenue = Payment.objects.filter(status="completed").aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        total_refunds = Refund.objects.filter(status="completed").aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        total_expenses = SupplierPayment.objects.aggregate(s=Sum("amount"))["s"] or Decimal("0.00")

        inventory_value = Decimal("0.00")
        low_stock_count = 0
        out_of_stock_count = 0
        total_units = 0
        for inv in Inventory.objects.select_related("variant").all():
            total_units += max(0, inv.quantity_on_hand)
            inventory_value += Decimal(max(0, inv.quantity_on_hand)) * inv.variant.price
            if inv.is_out_of_stock:
                out_of_stock_count += 1
            elif inv.is_low_stock:
                low_stock_count += 1

        orders_by_status = list(
            Order.objects.values("status").annotate(count=Count("id")).order_by("status")
        )
        revenue_by_day = [
            {"date": str(row["day"]), "revenue": float(row["revenue"] or 0), "orders": row["orders"]}
            for row in Order.objects.annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(revenue=Sum("total_amount"), orders=Count("id"))
            .order_by("day")[:30]
        ]
        top_products = [
            {"name": row["product_name"], "units": row["units"], "revenue": float(row["revenue"] or 0)}
            for row in OrderItem.objects.values("product_name")
            .annotate(units=Sum("quantity"), revenue=Sum("line_total"))
            .order_by("-revenue")[:6]
        ]
        category_performance = [
            {"category": row["variant__product__category__name"] or "Uncategorized", "revenue": float(row["revenue"] or 0), "units": row["units"]}
            for row in OrderItem.objects.values("variant__product__category__name")
            .annotate(revenue=Sum("line_total"), units=Sum("quantity"))
            .order_by("-revenue")[:8]
        ]
        warehouse_capacity = [
            {
                "warehouse": w.name,
                "code": w.code,
                "capacity": w.capacity_units,
                "used": sum(i.quantity_on_hand for i in w.inventory_items.all()),
            }
            for w in Warehouse.objects.prefetch_related("inventory_items").all()
        ]

        return Response({
            "kpis": {
                "total_revenue": float(total_revenue),
                "total_refunds": float(total_refunds),
                "total_expenses": float(total_expenses),
                "net_profit": float(total_revenue - total_refunds - total_expenses),
                "total_orders": Order.objects.count(),
                "total_products": Product.objects.count(),
                "total_variants": ProductVariant.objects.count(),
                "total_customers": Customer.objects.count(),
                "total_employees": User.objects.exclude(user_type="customer").count(),
                "total_suppliers": Supplier.objects.count(),
                "total_warehouses": Warehouse.objects.count(),
                "total_inventory_value": float(inventory_value.quantize(Decimal("0.01"))),
                "total_stock_units": total_units,
                "low_stock_alerts": low_stock_count,
                "out_of_stock_alerts": out_of_stock_count,
                "pending_returns": ReturnRequest.objects.filter(status__in=["requested", "under_review"]).count(),
                "pending_purchase_orders": PurchaseOrder.objects.filter(status__in=["draft", "pending_approval"]).count(),
                "pending_transfers": StockTransfer.objects.filter(status__in=["pending", "approved", "dispatched"]).count(),
            },
            "orders_by_status": orders_by_status,
            "revenue_by_day": revenue_by_day,
            "top_products": top_products,
            "category_performance": category_performance,
            "warehouse_capacity": warehouse_capacity,
        })
