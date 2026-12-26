from django.db import transaction
from rest_framework import generics, serializers, status
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import codes
from .code_delivery import DeliveryError, send_code
from .models import CartItem, Item, Order
from .orders import CheckoutError, checkout, get_cart, line_problem, cart_totals, shop_is_visible
from .serializers import DEFAULT_LANGUAGE, absolute_url, localized


class IsVerifiedBuyer(BasePermission):
    """Cart and checkout need a logged-in customer with a verified phone or email."""

    message = 'Verify your phone (Telegram bot) or your email before you buy.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_verified_buyer)


def _lang(request):
    return request.query_params.get('lang', DEFAULT_LANGUAGE)


def _image_url(request, item):
    return absolute_url(request, item.image) if item else None


def _line_json(line, request):
    item, lang = line.item, _lang(request)
    return {
        'id': line.pk,
        'item_id': item.pk,
        'name': localized(item, 'name', lang),
        'image': _image_url(request, item),
        'kind': item.kind,
        'price_type': item.price_type,
        'unit_price': item.price,
        'quantity': line.quantity,
        'line_total': None if item.price is None else item.price * line.quantity,
        'problem': line_problem(item, line.quantity),
    }


def _cart_json(cart, request):
    lang = _lang(request)
    groups = []
    total = 0
    has_unpriced = False
    for group in cart_totals(cart):
        shop = group['shop']
        total += group['subtotal']
        has_unpriced = has_unpriced or group['has_unpriced']
        groups.append({
            'shop': {'id': shop.pk, 'slug': shop.slug, 'name': localized(shop, 'name', lang)},
            'lines': [_line_json(line, request) for line in group['lines']],
            'subtotal': group['subtotal'],
            'has_unpriced': group['has_unpriced'],
        })
    return {'shops': groups, 'total': total, 'has_unpriced': has_unpriced}


class CartView(APIView):
    """GET /api/v1/cart/ — the cart grouped by shop."""

    permission_classes = [IsVerifiedBuyer]

    def get(self, request):
        return Response(_cart_json(get_cart(request.user), request))


class AddToCartSerializer(serializers.Serializer):
    item = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=999, default=1)


class CartItemsView(APIView):
    """POST /api/v1/cart/items/ with {item, quantity}: sets the quantity (adds the line if new)."""

    permission_classes = [IsVerifiedBuyer]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        item = (
            Item.objects.select_related('shop__floor')
            .filter(pk=data['item'])
            .first()
        )
        if item is None or not shop_is_visible(item.shop):
            raise NotFound('This item is not available.')
        problem = line_problem(item, data['quantity'])
        if problem:
            return Response({'detail': problem}, status=status.HTTP_400_BAD_REQUEST)

        cart = get_cart(request.user)
        CartItem.objects.update_or_create(cart=cart, item=item, defaults={'quantity': data['quantity']})
        return Response(_cart_json(cart, request), status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    """PATCH /api/v1/cart/items/<item_id>/ {quantity}: 0 removes the line. DELETE removes it too."""

    permission_classes = [IsVerifiedBuyer]

    def _line(self, request, item_id):
        cart = get_cart(request.user)
        line = cart.lines.select_related('item__shop__floor').filter(item_id=item_id).first()
        if line is None:
            raise NotFound('This item is not in your cart.')
        return cart, line

    def patch(self, request, item_id):
        cart, line = self._line(request, item_id)
        try:
            quantity = int(request.data.get('quantity', line.quantity))
        except (TypeError, ValueError):
            return Response({'detail': 'Quantity must be a whole number.'}, status=status.HTTP_400_BAD_REQUEST)
        if quantity <= 0:
            line.delete()
        else:
            if quantity > 999:
                return Response({'detail': 'Quantity is too large.'}, status=status.HTTP_400_BAD_REQUEST)
            problem = line_problem(line.item, quantity)
            if problem:
                return Response({'detail': problem}, status=status.HTTP_400_BAD_REQUEST)
            line.quantity = quantity
            line.save(update_fields=['quantity'])
        return Response(_cart_json(cart, request))

    def delete(self, request, item_id):
        cart, line = self._line(request, item_id)
        line.delete()
        return Response(_cart_json(cart, request))


class CheckoutCodeView(APIView):
    """POST /api/v1/cart/checkout/code/ — send the code that confirms the checkout."""

    permission_classes = [IsVerifiedBuyer]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request):
        if not get_cart(request.user).lines.exists():
            return Response({'detail': 'The cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)
        if codes.recently_sent(request.user, 'checkout'):
            return Response({'detail': 'A code was just sent. Wait a minute.'}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        try:
            channel = send_code(request.user, 'checkout')
        except DeliveryError:
            return Response({'detail': 'The code could not be sent. Try again.'},
                            status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({'channel': channel})


class CheckoutView(APIView):
    """POST /api/v1/cart/checkout/ {code} — one order per shop, all or nothing."""

    permission_classes = [IsVerifiedBuyer]

    def post(self, request):
        with transaction.atomic():
            # A wrong code returns normally, so the failed try is saved.
            if codes.use_code(request.user, 'checkout', request.data.get('code', '')) is None:
                return Response({'detail': 'The code is wrong or expired.'}, status=status.HTTP_400_BAD_REQUEST)
            try:
                with transaction.atomic():
                    orders = checkout(request.user)
            except CheckoutError as error:
                transaction.set_rollback(True)  # the code stays usable after the cart is fixed
                return Response({'detail': error.problems}, status=status.HTTP_400_BAD_REQUEST)
        return Response([_order_json(o, request) for o in orders], status=status.HTTP_201_CREATED)


def _order_shop_json(shop, lang):
    """Where to find the shop. A shop the site does not show has no page, so only its name stays."""
    visible = shop_is_visible(shop)
    floor = shop.floor
    return {
        'id': shop.pk,
        'name': localized(shop, 'name', lang),
        'slug': shop.slug if visible else None,
        'floor': {'id': floor.pk, 'number': floor.number, 'name': localized(floor, 'name', lang)} if visible else None,
        'zone_id': shop.zone_id if visible else None,
    }


def _order_json(order, request):
    lang = _lang(request)
    return {
        'id': order.pk,
        'number': order.number,
        'shop': _order_shop_json(order.shop, lang),
        'status': order.status,
        'total': order.total,
        'has_unpriced_items': order.has_unpriced_items,
        'created_at': order.created_at,
        'lines': [
            # Name and price are as bought; the picture is the item's current one.
            {'item_id': line.item_id, 'name': localized(line, 'name', lang), 'image': _image_url(request, line.item),
             'quantity': line.quantity, 'unit_price': line.unit_price, 'price_type': line.price_type}
            for line in order.lines.all()
        ],
    }


class OrderListView(APIView):
    """GET /api/v1/orders/ — the customer's own orders."""

    permission_classes = [IsVerifiedBuyer]

    def get(self, request):
        orders = Order.objects.filter(user=request.user).select_related('shop__floor').prefetch_related('lines__item')
        return Response([_order_json(o, request) for o in orders])


class OrderDetailView(APIView):
    permission_classes = [IsVerifiedBuyer]

    def get(self, request, pk):
        order = Order.objects.select_related('shop__floor').prefetch_related('lines__item').filter(pk=pk, user=request.user).first()
        if order is None:
            raise NotFound('Order not found.')
        return Response(_order_json(order, request))
