from decimal import Decimal
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from apps.audit.services import log_audit
from apps.carts.models import Cart
from apps.core.utils import generate_code
from apps.customers.models import Customer, LoyaltyPointTransaction
from apps.discounts.models import Coupon, CouponUsage
from apps.inventory.services import apply_stock_change
from apps.notifications.services import create_notification
from apps.payments.models import Invoice, Payment
from apps.products.models import ProductVariant
from apps.rbac.permissions import HasRBACPermission
from apps.warehouses.models import Warehouse
from .models import Order, OrderItem, OrderStatusHistory
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = (
        Order.objects.select_related("customer", "warehouse", "user")
        .prefetch_related("items", "status_history__changed_by")
        .all()
    )
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "payment_status", "payment_method", "warehouse", "customer"]
    search_fields = ["order_number", "customer__full_name", "customer__email", "coupon_code"]
    ordering_fields = ["created_at", "total_amount", "status"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.has_rbac_permission("orders.view"):
            return qs
        return qs.filter(user=user)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        user = request.user
        customer_id = request.data.get("customer")
        if customer_id and user.has_rbac_permission("orders.create"):
            customer = Customer.objects.filter(pk=customer_id).first()
        else:
            customer, _ = Customer.objects.get_or_create(
                user=user,
                defaults={"full_name": user.get_full_name() or user.email, "email": user.email},
            )
        if not customer:
            return Response({"error": True, "message": "Customer not found."}, status=400)

        items_payload = request.data.get("items")
        coupon_obj = None
        cart = None
        if not items_payload:
            cart = Cart.objects.filter(user=user).prefetch_related("items__variant__product", "items__variant__size", "items__variant__color").first()
            if not cart or not cart.items.exists():
                return Response({"error": True, "message": "Cart is empty and no items provided."}, status=400)
            items_payload = [{"variant": ci.variant.id, "quantity": ci.quantity} for ci in cart.items.all()]
            coupon_obj = cart.coupon

        coupon_code = (request.data.get("coupon_code") or "").strip().upper()
        if coupon_code and not coupon_obj:
            coupon_obj = Coupon.objects.filter(code__iexact=coupon_code).first()

        warehouse = Warehouse.objects.filter(pk=request.data.get("warehouse")).first() or Warehouse.objects.filter(is_active=True).first()
        payment_method = request.data.get("payment_method", "upi")
        shipping_address = request.data.get("shipping_address", "")
        notes = request.data.get("notes", "")

        order = Order.objects.create(
            order_number=generate_code("ORD", 6),
            customer=customer,
            user=user,
            warehouse=warehouse,
            status="pending",
            payment_status="paid" if request.data.get("mark_paid", True) else "pending",
            payment_method=payment_method,
            shipping_address=shipping_address,
            notes=notes,
        )

        subtotal = Decimal("0.00")
        for entry in items_payload:
            variant = ProductVariant.objects.select_related("product", "size", "color").filter(pk=entry.get("variant")).first()
            if not variant:
                continue
            qty = max(1, int(entry.get("quantity", 1)))
            unit_price = variant.effective_price
            item = OrderItem.objects.create(
                order=order,
                variant=variant,
                product_name=variant.product.name,
                sku=variant.sku,
                size_name=variant.size.name,
                color_name=variant.color.name,
                quantity=qty,
                unit_price=unit_price,
                line_total=unit_price * qty,
            )
            subtotal += item.line_total
            if warehouse:
                apply_stock_change(
                    warehouse=warehouse,
                    variant=variant,
                    quantity_delta=-qty,
                    movement_type="out_sale",
                    user=user,
                    reference_type="Order",
                    reference_id=order.order_number,
                    notes="Order placed",
                    allow_negative=True,
                )

        discount_amount = Decimal("0.00")
        if coupon_obj:
            valid, _ = coupon_obj.is_currently_valid(subtotal)
            if valid:
                discount_amount = coupon_obj.calculate_discount(subtotal)
                order.coupon_code = coupon_obj.code
                coupon_obj.used_count += 1
                coupon_obj.save(update_fields=["used_count", "updated_at"])
                CouponUsage.objects.create(
                    coupon=coupon_obj,
                    customer=customer,
                    order_number=order.order_number,
                    discount_applied=discount_amount,
                )

        taxable = max(Decimal("0.00"), subtotal - discount_amount)
        tax_amount = (taxable * Decimal("0.12")).quantize(Decimal("0.01"))
        shipping_amount = Decimal("0.00") if subtotal >= Decimal("1999.00") else Decimal("99.00")
        order.subtotal = subtotal
        order.discount_amount = discount_amount
        order.tax_amount = tax_amount
        order.shipping_amount = shipping_amount
        order.total_amount = taxable + tax_amount + shipping_amount
        order.save()

        OrderStatusHistory.objects.create(order=order, status="pending", notes="Order created", changed_by=user)

        if order.payment_status == "paid":
            Payment.objects.create(
                order=order,
                reference_id=generate_code("TXN", 8),
                method=payment_method,
                amount=order.total_amount,
                status="completed",
                idempotency_key=generate_code("IDEM", 10),
            )
        Invoice.objects.create(
            order=order,
            invoice_number=generate_code("INV", 6),
            subtotal=order.subtotal,
            tax_amount=order.tax_amount,
            discount_amount=order.discount_amount,
            total_amount=order.total_amount,
        )

        # Update customer metrics & loyalty points
        points_earned = int(order.total_amount // Decimal("100"))
        customer.total_orders += 1
        customer.total_spent += order.total_amount
        customer.loyalty_points += points_earned
        if customer.total_spent >= Decimal("25000"):
            customer.segment = "vip"
        elif customer.total_orders >= 3:
            customer.segment = "regular"
        customer.save()
        if points_earned > 0:
            LoyaltyPointTransaction.objects.create(
                customer=customer, points=points_earned, reason=f"Order {order.order_number}", reference_id=order.order_number
            )

        if cart:
            cart.items.all().delete()
            cart.coupon = None
            cart.save()

        create_notification(
            user=user,
            title=f"Order {order.order_number} placed",
            message=f"Your order totaling {order.total_amount} has been placed successfully.",
            event_type="order_created",
            link=f"/orders",
        )
        log_audit(
            action="create",
            module="orders",
            user=user,
            record_type="Order",
            record_id=order.id,
            description=f"Order {order.order_number} placed for {order.total_amount}",
            request=request,
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    def _transition(self, request, order, new_status, note):
        if new_status != "cancelled" and not request.user.has_rbac_permission("orders.process"):
            return Response({"error": True, "message": "Permission denied."}, status=403)
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
        OrderStatusHistory.objects.create(order=order, status=new_status, notes=note, changed_by=request.user)
        if order.user:
            create_notification(
                user=order.user,
                title=f"Order {order.order_number}: {new_status.replace('_', ' ').title()}",
                message=note,
                event_type="order_status",
                link="/orders",
            )
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        return self._transition(request, self.get_object(), "confirmed", "Order confirmed by operations")

    @action(detail=True, methods=["post"])
    def process(self, request, pk=None):
        return self._transition(request, self.get_object(), "processing", "Order is being processed")

    @action(detail=True, methods=["post"])
    def pack(self, request, pk=None):
        return self._transition(request, self.get_object(), "packed", "Order packed and ready for dispatch")

    @action(detail=True, methods=["post"])
    def ship(self, request, pk=None):
        return self._transition(request, self.get_object(), "shipped", "Order shipped via carrier")

    @action(detail=True, methods=["post"])
    def deliver(self, request, pk=None):
        return self._transition(request, self.get_object(), "delivered", "Order delivered to customer")

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.user != request.user and not request.user.has_rbac_permission("orders.cancel"):
            return Response({"error": True, "message": "Permission denied."}, status=403)
        if order.status in ("delivered", "cancelled", "returned"):
            return Response({"error": True, "message": f"Order cannot be cancelled from '{order.status}'."}, status=400)
        if order.warehouse:
            for item in order.items.all():
                apply_stock_change(
                    warehouse=order.warehouse,
                    variant=item.variant,
                    quantity_delta=item.quantity,
                    movement_type="in_return",
                    user=request.user,
                    reference_type="OrderCancel",
                    reference_id=order.order_number,
                    notes="Stock restored due to order cancellation",
                )
        log_audit(
            action="cancel",
            module="orders",
            user=request.user,
            record_type="Order",
            record_id=order.id,
            description=f"Cancelled order {order.order_number}",
            request=request,
        )
        return self._transition(request, order, "cancelled", request.data.get("reason", "Order cancelled"))
