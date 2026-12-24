"""Cart rules and checkout. Kept out of the views so the rules can be tested directly."""

import uuid

from django.db import transaction
from django.utils import timezone

from .models import Cart, Item, Order, OrderItem, Shop
from .notifications import notify_new_order


class CheckoutError(Exception):
    """Raised with a list of messages when the cart cannot be checked out."""

    def __init__(self, problems):
        super().__init__('; '.join(problems))
        self.problems = problems


def shop_is_visible(shop):
    return shop.is_active and shop.status == Shop.Status.PUBLISHED and shop.floor.is_published


def line_problem(item, quantity):
    """Return a reason the item cannot be bought in this quantity, or None if it can."""
    if not shop_is_visible(item.shop):
        return f'{item.name_uz_lat}: the shop is not open for orders.'
    if not item.is_available:
        return f'{item.name_uz_lat}: not available now.'
    if item.sellable_quantity is not None and quantity > item.sellable_quantity:
        return f'{item.name_uz_lat}: only {item.sellable_quantity} ready to sell.'
    return None


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def new_order_number():
    return 'M' + uuid.uuid4().hex[:8].upper()


@transaction.atomic
def checkout(user):
    """Turn the cart into one order per shop, then empty the cart.

    All or nothing: if any line is not valid, no order is created.
    """
    cart = Cart.objects.select_for_update().get_or_create(user=user)[0]
    lines = list(cart.lines.select_related('item__shop__floor'))
    if not lines:
        raise CheckoutError(['The cart is empty.'])

    problems = [p for p in (line_problem(line.item, line.quantity) for line in lines) if p]
    if problems:
        raise CheckoutError(problems)

    by_shop = {}
    for line in lines:
        by_shop.setdefault(line.item.shop, []).append(line)

    orders = []
    for shop, shop_lines in by_shop.items():
        order = Order.objects.create(
            number=new_order_number(),
            user=user,
            shop=shop,
            buyer_phone=user.phone or '',
            buyer_email=user.email or '',
        )
        total = 0
        for line in shop_lines:
            item = line.item
            OrderItem.objects.create(
                order=order,
                item=item,
                # Snapshot in all 4 languages: later renames do not change the order.
                name_uz_lat=item.name_uz_lat,
                name_uz_cyr=item.name_uz_cyr,
                name_ru=item.name_ru,
                name_en=item.name_en,
                unit_price=item.price,
                price_type=item.price_type,
                quantity=line.quantity,
            )
            if item.price is None:
                order.has_unpriced_items = True
            else:
                total += item.price * line.quantity
        order.total = total
        order.save(update_fields=['total', 'has_unpriced_items'])
        notify_new_order(order)
        orders.append(order)

    cart.lines.all().delete()
    Cart.objects.filter(pk=cart.pk).update(updated_at=timezone.now())
    return orders


def cart_totals(cart):
    """Group the cart by shop and compute subtotals. Items with no price are counted separately."""
    groups = {}
    for line in cart.lines.select_related('item__shop__floor').order_by('item__shop__name_uz_lat', 'item__name_uz_lat'):
        shop = line.item.shop
        group = groups.setdefault(shop.pk, {'shop': shop, 'lines': [], 'subtotal': 0, 'has_unpriced': False})
        group['lines'].append(line)
        if line.item.price is None:
            group['has_unpriced'] = True
        else:
            group['subtotal'] += line.item.price * line.quantity
    return list(groups.values())
