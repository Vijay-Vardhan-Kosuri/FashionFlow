from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from apps.core.utils import generate_code
from apps.rbac.permissions import HasRBACPermission
from .models import Shipment, ShipmentTracking, ShippingMethod
from .serializers import ShipmentSerializer, ShippingMethodSerializer


class ShippingMethodViewSet(viewsets.ModelViewSet):
    queryset = ShippingMethod.objects.all()
    serializer_class = ShippingMethodSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "shipping.view",
        "retrieve": "shipping.view",
        "create": "shipping.manage",
        "update": "shipping.manage",
        "destroy": "shipping.manage",
    }
    pagination_class = None


class ShipmentViewSet(viewsets.ModelViewSet):
    queryset = Shipment.objects.select_related("order", "method").prefetch_related("tracking_events").all()
    serializer_class = ShipmentSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "shipping.view",
        "retrieve": "shipping.view",
        "create": "shipping.manage",
        "update_status": "shipping.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["status", "carrier", "order"]
    search_fields = ["tracking_number", "order__order_number"]

    def perform_create(self, serializer):
        shipment = serializer.save(tracking_number=generate_code("TRK", 9))
        ShipmentTracking.objects.create(
            shipment=shipment,
            status="pending",
            location="Origin Hub",
            message="Shipment label created",
        )

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        shipment = self.get_object()
        new_status = request.data.get("status", shipment.status)
        location = request.data.get("location", "Transit Hub")
        message = request.data.get("message", f"Status updated to {new_status}")
        shipment.status = new_status
        if new_status == "dispatched":
            shipment.dispatched_at = timezone.now()
            shipment.order.status = "shipped"
            shipment.order.save(update_fields=["status", "updated_at"])
        elif new_status == "delivered":
            shipment.delivered_at = timezone.now()
            shipment.order.status = "delivered"
            shipment.order.save(update_fields=["status", "updated_at"])
        shipment.save()
        ShipmentTracking.objects.create(
            shipment=shipment, status=new_status, location=location, message=message
        )
        return Response(ShipmentSerializer(shipment).data)
