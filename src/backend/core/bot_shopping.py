"""Cart, checkout and orders in the bot.

Only a linked, verified customer gets here: every function takes the Telegram id of the person
who pressed the button and works with that account only. No code is asked at checkout in the
bot (decisions 2026-12-24): Telegram already proves who is pressing.
"""

import hashlib

from django.db import transaction

from .bot_catalog import money, price_text, visible_items
from .bot_lang import toggle_order_updates, wants_order_updates
from .bot_screen import PAGE_SIZE, Button, Screen, pager, site_row
from .bot_texts import t
from .models import CartItem, Order, User
from .orders import CheckoutError, cart_totals, checkout, get_cart, shop_is_visible
from .serializers import localized

MAX_QUANTITY = 999


def buyer_for(telegram_id):
    user = User.objects.filter(telegram_id=telegram_id, is_active=True).first()
    return user if user and user.is_verified_buyer else None


def need_link(lang):
    return Screen(t('need_link', lang))


def problem(item, quantity, lang):
    """Why this quantity cannot be bought, in the buyer's language. The same rules as orders.line_problem."""
    name = localized(item, 'name', lang)
    if not shop_is_visible(item.shop):
        return t('problem_shop_closed', lang, name=name)
    if not item.is_available:
        return t('problem_unavailable', lang, name=name)
    if item.sellable_quantity is not None and quantity > item.sellable_quantity:
        return t('problem_quantity', lang, name=name, count=item.sellable_quantity)
    if quantity > MAX_QUANTITY:
        return t('problem_max', lang)
    return None


def add_one(telegram_id, item_id, lang):
    """Put one more of the item in the cart. Returns the short notice to show."""
    user = buyer_for(telegram_id)
    if user is None:
        return None
    item = visible_items().filter(pk=item_id).first()
    if item is None:
        return t('not_found', lang)
    with transaction.atomic():
        cart = get_cart(user)
        line, _ = CartItem.objects.select_for_update().get_or_create(cart=cart, item=item, defaults={'quantity': 0})
        reason = problem(item, line.quantity + 1, lang)
        if reason:
            if line.quantity == 0:
                line.delete()
            return reason
        line.quantity += 1
        line.save(update_fields=['quantity'])
    return t('added', lang)


def change(telegram_id, item_id, step, lang):
    """+1 or -1 on a cart line; 0 removes it. Returns a notice when the change is not possible."""
    user = buyer_for(telegram_id)
    if user is None:
        return None
    with transaction.atomic():
        line = (
            CartItem.objects.select_for_update(of=('self',))
            .select_related('item__shop__floor')
            .filter(cart__user=user, item_id=item_id)
            .first()
        )
        if line is None:
            return t('cart_changed', lang)
        quantity = line.quantity + step
        if step == 0 or quantity <= 0:
            line.delete()
            return None
        reason = problem(line.item, quantity, lang) if step > 0 else None
        if reason:
            return reason
        line.quantity = quantity
        line.save(update_fields=['quantity'])
    return None


def _fingerprint(groups):
    """Changes when a line, a quantity or a price changes. Stops confirming a cart the buyer did not see."""
    parts = sorted(
        f'{line.item_id}:{line.quantity}:{line.item.price}' for group in groups for line in group['lines']
    )
    return hashlib.sha256('|'.join(parts).encode()).hexdigest()[:12]


def _cart_lines(groups, lang):
    lines, total, unpriced = [], 0, False
    for group in groups:
        lines += ['', f"🏬 {localized(group['shop'], 'name', lang)}"]
        for line in group['lines']:
            item = line.item
            amount = price_text(item, lang)
            lines.append(f"• {localized(item, 'name', lang)} — {line.quantity} × {amount}")
        total += group['subtotal']
        unpriced = unpriced or group['has_unpriced']
    lines += ['', f"{t('total', lang)}: {t('price_fixed', lang, price=money(total))}"]
    if unpriced:
        lines.append(t('unpriced_note', lang))
    return lines


def cart(telegram_id, lang):
    user = buyer_for(telegram_id)
    if user is None:
        return need_link(lang)
    groups = cart_totals(get_cart(user))
    if not groups:
        return Screen(t('cart_empty', lang), [[Button(t('menu_catalog', lang), 'cats:0')]])
    lines = [t('cart_title', lang)] + _cart_lines(groups, lang)
    rows, problems = [], []
    for group in groups:
        for line in group['lines']:
            key = line.item_id.hex
            name = localized(line.item, 'name', lang)
            rows.append([Button(f'{name} × {line.quantity}', f'item:{key}')])
            rows.append([Button('➖', f'dec:{key}'), Button('➕', f'inc:{key}'), Button('❌', f'rm:{key}')])
            reason = problem(line.item, line.quantity, lang)
            if reason:
                problems.append(f'⚠️ {reason}')
    if problems:
        lines += [''] + problems
    else:
        rows.append([Button(t('checkout', lang), 'co')])
    rows += site_row('/cart', lang)
    return Screen('\n'.join(lines), rows)


def confirm(telegram_id, lang):
    user = buyer_for(telegram_id)
    if user is None:
        return need_link(lang)
    groups = cart_totals(get_cart(user))
    if not groups or any(problem(l.item, l.quantity, lang) for g in groups for l in g['lines']):
        return cart(telegram_id, lang)
    lines = [t('confirm_checkout', lang)] + _cart_lines(groups, lang)
    rows = [
        [Button(t('yes_order', lang), f'ok:{_fingerprint(groups)}')],
        [Button(t('back', lang), 'cart')],
    ]
    return Screen('\n'.join(lines), rows)


def place_order(telegram_id, fingerprint, lang):
    user = buyer_for(telegram_id)
    if user is None:
        return need_link(lang)
    try:
        with transaction.atomic():
            user_cart = get_cart(user)
            # Lock the lines so they cannot change between the comparison and the order.
            list(user_cart.lines.select_for_update())
            groups = cart_totals(user_cart)
            if not groups:
                return orders(telegram_id, lang)  # the button was pressed twice: show the orders, not an error
            if _fingerprint(groups) != fingerprint:
                screen = cart(telegram_id, lang)
                return Screen(f"{t('cart_changed', lang)}\n\n{screen.text}", screen.rows)
            placed = checkout(user)
    except CheckoutError:
        return cart(telegram_id, lang)  # the cart screen says what is wrong, in the buyer's language
    numbers = ', '.join(order.number for order in placed)
    return Screen(t('ordered', lang, numbers=numbers), [[Button(t('menu_orders', lang), 'orders:0')]])


def _updates_button(telegram_id, lang):
    key = 'updates_on' if wants_order_updates(telegram_id) else 'updates_off'
    return Button(t(key, lang), 'mute')


def orders(telegram_id, lang, page=0):
    user = buyer_for(telegram_id)
    if user is None:
        return need_link(lang)
    query = Order.objects.filter(user=user).order_by('-created_at', 'pk')
    total = query.count()
    if not total:
        return Screen(t('no_orders', lang), [[_updates_button(telegram_id, lang)]])
    rows = [
        [Button(f"{o.number} — {t(f'status_{o.status}', lang)}", f'order:{o.pk.hex}')]
        for o in query[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    ]
    rows += pager('orders', page, total)
    rows.append([_updates_button(telegram_id, lang)])
    rows += site_row('/orders', lang)
    return Screen(t('orders_title', lang), rows)


def order_card(telegram_id, lang, order_id):
    user = buyer_for(telegram_id)
    if user is None:
        return need_link(lang)
    order = Order.objects.filter(pk=order_id, user=user).select_related('shop').prefetch_related('lines').first()
    if order is None:
        return Screen(t('not_found', lang), [[Button(t('back', lang), 'orders:0')]])
    lines = [
        t('order', lang, number=order.number),
        f"{t('status', lang)}: {t(f'status_{order.status}', lang)}",
        f"{t('shop', lang)}: {localized(order.shop, 'name', lang)}",
        '',
    ]
    for line in order.lines.all():
        price = t('price_ask', lang) if line.unit_price is None else t('price_fixed', lang, price=money(line.unit_price))
        lines.append(f"• {localized(line, 'name', lang)} — {line.quantity} × {price}")
    lines += ['', f"{t('total', lang)}: {t('price_fixed', lang, price=money(order.total))}"]
    if order.has_unpriced_items:
        lines.append(t('unpriced_note', lang))
    return Screen('\n'.join(lines), [[Button(t('back', lang), 'orders:0')]])
