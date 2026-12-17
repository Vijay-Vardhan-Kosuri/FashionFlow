from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.discounts.models import Coupon
from apps.products.models import ProductVariant
from .models import Cart, CartItem
from .serializers import CartSerializer


def _get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart = _get_cart(request.user)
        return Response(CartSerializer(cart).data)


class CartAddItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = _get_cart(request.user)
        variant_id = request.data.get("variant")
        quantity = max(1, int(request.data.get("quantity", 1)))
        variant = ProductVariant.objects.filter(pk=variant_id, is_active=True).first()
        if not variant:
            return Response({"error": True, "message": "Product variant not found."}, status=404)
        item, created = CartItem.objects.get_or_create(cart=cart, variant=variant, defaults={"quantity": quantity})
        if not created:
            item.quantity += quantity
            item.save(update_fields=["quantity", "updated_at"])
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)


class CartUpdateItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, item_id):
        cart = _get_cart(request.user)
        item = CartItem.objects.filter(pk=item_id, cart=cart).first()
        if not item:
            return Response({"error": True, "message": "Cart item not found."}, status=404)
        quantity = int(request.data.get("quantity", 1))
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save(update_fields=["quantity", "updated_at"])
        return Response(CartSerializer(cart).data)

    def delete(self, request, item_id):
        cart = _get_cart(request.user)
        CartItem.objects.filter(pk=item_id, cart=cart).delete()
        return Response(CartSerializer(cart).data)


class CartApplyCouponView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = _get_cart(request.user)
        code = (request.data.get("code") or "").strip().upper()
        if not code:
            cart.coupon = None
            cart.save(update_fields=["coupon", "updated_at"])
            return Response(CartSerializer(cart).data)
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if not coupon:
            return Response({"error": True, "message": "Coupon not found."}, status=404)
        valid, msg = coupon.is_currently_valid(cart.subtotal)
        if not valid:
            return Response({"error": True, "message": msg}, status=400)
        cart.coupon = coupon
        cart.save(update_fields=["coupon", "updated_at"])
        return Response(CartSerializer(cart).data)


class CartClearView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = _get_cart(request.user)
        cart.items.all().delete()
        cart.coupon = None
        cart.save(update_fields=["coupon", "updated_at"])
        return Response(CartSerializer(cart).data)
