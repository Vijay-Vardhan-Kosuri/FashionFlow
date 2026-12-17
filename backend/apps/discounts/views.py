from decimal import Decimal
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from apps.rbac.permissions import HasRBACPermission
from .models import Coupon, CouponUsage, Promotion, PromotionalBanner
from .serializers import CouponSerializer, CouponUsageSerializer, PromotionSerializer, PromotionalBannerSerializer


class CouponViewSet(viewsets.ModelViewSet):
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "discounts.view",
        "retrieve": "discounts.view",
        "validate_code": "discounts.view",
        "create": "discounts.manage",
        "update": "discounts.manage",
        "partial_update": "discounts.manage",
        "destroy": "discounts.manage",
    }
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["discount_type", "is_active"]
    search_fields = ["code", "name"]

    @action(detail=False, methods=["post"], url_path="validate")
    def validate_code(self, request):
        code = (request.data.get("code") or "").strip().upper()
        amount = Decimal(str(request.data.get("order_amount") or "0"))
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if not coupon:
            return Response({"valid": False, "message": "Coupon code not found."}, status=status.HTTP_404_NOT_FOUND)
        valid, msg = coupon.is_currently_valid(amount)
        discount = coupon.calculate_discount(amount) if valid else Decimal("0.00")
        return Response({
            "valid": valid,
            "message": msg,
            "code": coupon.code,
            "discount_amount": str(discount),
            "coupon": CouponSerializer(coupon).data,
        })


class PromotionViewSet(viewsets.ModelViewSet):
    queryset = Promotion.objects.select_related("category").all()
    serializer_class = PromotionSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "discounts.view",
        "retrieve": "discounts.view",
        "create": "discounts.manage",
        "update": "discounts.manage",
        "partial_update": "discounts.manage",
        "destroy": "discounts.manage",
    }


class CouponUsageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CouponUsage.objects.select_related("coupon", "customer").all()
    serializer_class = CouponUsageSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "discounts.view"


class PromotionalBannerViewSet(viewsets.ModelViewSet):
    queryset = PromotionalBanner.objects.all()
    serializer_class = PromotionalBannerSerializer
    permission_classes = [HasRBACPermission]
    action_permissions = {
        "list": "discounts.view",
        "retrieve": "discounts.view",
        "create": "discounts.manage",
        "update": "discounts.manage",
        "partial_update": "discounts.manage",
        "destroy": "discounts.manage",
    }
