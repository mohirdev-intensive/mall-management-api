"""Catalog screens: categories and floors -> shops -> shop card -> items, plus search.

Open to everyone. Only what the website shows is shown here (same visibility rules).
"""

from django.db.models import Q

from .bot_screen import PAGE_SIZE, Button, Screen, pager, site_row
from .bot_texts import t
from .catalog_views import ALL_LANGUAGE_NAME_FIELDS
from .models import Category, Floor, Item, Shop
from .serializers import localized

SEARCH_LIMIT = 10
MIN_QUERY, MAX_QUERY = 2, 60


def visible_shops():
    return (
        Shop.objects.filter(is_active=True, status=Shop.Status.PUBLISHED, floor__is_published=True)
        .select_related('floor', 'category')
        .order_by('name_uz_lat', 'pk')
    )


def visible_items():
    return Item.objects.filter(
        shop__is_active=True, shop__status=Shop.Status.PUBLISHED, shop__floor__is_published=True,
    ).select_related('shop__floor')


def money(value):
    return f'{value:,}'.replace(',', ' ')


def price_text(item, lang):
    if item.price is None:
        return t('price_ask', lang)
    key = 'price_from' if item.price_type == Item.PriceType.FROM else 'price_fixed'
    return t(key, lang, price=money(item.price))


def _back(data, lang):
    return [Button(t('back', lang), data)]


def not_found(lang):
    return Screen(t('not_found', lang), [_back('cats:0', lang)])


def _shop_buttons(shops, lang):
    return [[Button(localized(shop, 'name', lang), f'shop:{shop.pk.hex}')] for shop in shops]


def categories(lang, page=0):
    query = Category.objects.order_by('order', 'slug', 'pk')
    rows = [
        [Button(localized(c, 'name', lang), f'cat:{c.pk.hex}:0')]
        for c in query[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    ]
    rows += pager('cats', page, query.count())
    rows.append([Button(t('by_floor', lang), 'floors')])
    rows += site_row('/shops', lang)
    return Screen(t('catalog_title', lang), rows)


def floors(lang):
    rows = [
        [Button(localized(f, 'name', lang), f'flr:{f.pk.hex}:0')]
        for f in Floor.objects.filter(is_published=True)
    ]
    rows.append([Button(t('by_category', lang), 'cats:0')])
    return Screen(t('choose_floor', lang), rows)


def _shop_list(title, shops, prefix, page, back, lang):
    total = shops.count()
    rows = _shop_buttons(shops[page * PAGE_SIZE:(page + 1) * PAGE_SIZE], lang)
    rows += pager(prefix, page, total)
    rows.append(_back(back, lang))
    text = t('shops_in', lang, name=title) if total else f'{title}\n{t("no_shops", lang)}'
    return Screen(text, rows)


def category_shops(lang, category_id, page=0):
    category = Category.objects.filter(pk=category_id).first()
    if category is None:
        return not_found(lang)
    return _shop_list(localized(category, 'name', lang), visible_shops().filter(category=category),
                      f'cat:{category.pk.hex}', page, 'cats:0', lang)


def floor_shops(lang, floor_id, page=0):
    floor = Floor.objects.filter(pk=floor_id, is_published=True).first()
    if floor is None:
        return not_found(lang)
    return _shop_list(localized(floor, 'name', lang), visible_shops().filter(floor=floor),
                      f'flr:{floor.pk.hex}', page, 'floors', lang)


def shop_card(lang, shop_id):
    shop = visible_shops().filter(pk=shop_id).first()
    if shop is None:
        return not_found(lang)
    lines = [
        f"🏬 {localized(shop, 'name', lang)}",
        '',
        localized(shop, 'description', lang)[:600],
        '',
        f"{t('category', lang)}: {localized(shop.category, 'name', lang)}",
        f"{t('floor', lang)}: {localized(shop.floor, 'name', lang)}",
    ]
    if shop.phone:
        lines.append(f"{t('phone', lang)}: {shop.phone}")
    if shop.opens_at and shop.closes_at:
        lines.append(f"{t('hours', lang)}: {shop.opens_at:%H:%M}–{shop.closes_at:%H:%M}")
    if shop.telegram:
        lines.append(f'Telegram: @{shop.telegram.lstrip("@")}')
    lines += [link for link in (shop.instagram, shop.website) if link]
    rows = [[Button(t('products', lang), f'items:{shop.pk.hex}:0')]]
    rows += site_row(f'/shops/{shop.slug}', lang)
    rows.append(_back(f'cat:{shop.category.pk.hex}:0', lang))
    return Screen('\n'.join(lines), rows)


def shop_items(lang, shop_id, page=0):
    shop = visible_shops().filter(pk=shop_id).first()
    if shop is None:
        return not_found(lang)
    query = shop.items.order_by('name_uz_lat', 'pk')
    total = query.count()
    rows = [
        [Button(f"{localized(i, 'name', lang)} — {price_text(i, lang)}", f'item:{i.pk.hex}')]
        for i in query[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    ]
    rows += pager(f'items:{shop.pk.hex}', page, total)
    rows += site_row(f'/shops/{shop.slug}', lang)
    rows.append(_back(f'shop:{shop.pk.hex}', lang))
    title = f"{localized(shop, 'name', lang)}: {t('products', lang)}"
    return Screen(title if total else f'{title}\n{t("no_items", lang)}', rows)


def item_card(lang, item_id):
    item = visible_items().filter(pk=item_id).first()
    if item is None:
        return not_found(lang)
    lines = [localized(item, 'name', lang), f"{t('price', lang)}: {price_text(item, lang)}",
             f"{t('shop', lang)}: {localized(item.shop, 'name', lang)}"]
    rows = []
    if not item.is_available or item.sellable_quantity == 0:
        lines.append(t('unavailable', lang))
    else:
        if item.sellable_quantity is not None:
            lines.append(t('ready_count', lang, count=item.sellable_quantity))
        rows.append([Button(t('add_to_cart', lang), f'add:{item.pk.hex}'), Button(t('menu_cart', lang), 'cart')])
    rows += site_row(f'/shops/{item.shop.slug}', lang)
    rows.append(_back(f'items:{item.shop_id.hex}:0', lang))
    return Screen('\n'.join(lines), rows)


def search(lang, text):
    query = ' '.join(text.split())[:MAX_QUERY]
    if len(query) < MIN_QUERY:
        return Screen(t('search_prompt', lang))
    condition = Q()
    for name in ALL_LANGUAGE_NAME_FIELDS:
        condition |= Q(**{f'{name}__icontains': query})
    found = list(visible_shops().filter(condition).distinct()[:SEARCH_LIMIT + 1])
    if not found:
        return Screen(t('search_nothing', lang, query=query))
    lines = [t('search_results', lang, query=query)]
    if len(found) > SEARCH_LIMIT:
        lines.append(t('search_narrow', lang))
    return Screen('\n'.join(lines), _shop_buttons(found[:SEARCH_LIMIT], lang))
