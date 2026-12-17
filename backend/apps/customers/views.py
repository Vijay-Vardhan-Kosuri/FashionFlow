from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from apps.rbac.permissions import HasRBACPermission
from .models import Customer, CustomerAddress, LoyaltyPointTransaction
from .serializers import CustomerAddressSerializer, CustomerSerializer, LoyaltyPointTransactionSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.prefetch_related("addresses").all()
    serializer_class = CustomerSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "customers.view",
        "retrieve": "customers.view",
        "create": "customers.manage",
        "update": "customers.manage",
        "partial_update": "customers.manage",
        "destroy": "customers.manage",
        "adjust_points": "customers.manage",
        "me": "dashboard.view",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["segment", "is_active"]
    search_fields = ["full_name", "email", "phone"]
    ordering_fields = ["total_spent", "total_orders", "loyalty_points", "created_at"]

    @action(detail=True, methods=["post"], url_path="adjust-points")
    def adjust_points(self, request, pk=None):
        customer = self.get_object()
        points = int(request.data.get("points", 0))
        reason = request.data.get("reason", "Manual adjustment")
        customer.loyalty_points = max(0, customer.loyalty_points + points)
        customer.save(update_fields=["loyalty_points", "updated_at"])
        tx = LoyaltyPointTransaction.objects.create(customer=customer, points=points, reason=reason)
        return Response({"customer": CustomerSerializer(customer).data, "transaction": LoyaltyPointTransactionSerializer(tx).data})

    @action(detail=False, methods=["get"])
    def me(self, request):
        customer, _ = Customer.objects.get_or_create(
            user=request.user,
            defaults={"full_name": request.user.get_full_name() or request.user.email, "email": request.user.email},
        )
        return Response(CustomerSerializer(customer).data)


class CustomerAddressViewSet(viewsets.ModelViewSet):
    queryset = CustomerAddress.objects.all()
    serializer_class = CustomerAddressSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "dashboard.view"
    filterset_fields = ["customer", "address_type"]
