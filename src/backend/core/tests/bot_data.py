"""A small catalog shared by the bot tests."""

from core.models import Category, Floor, Item, Mall, Shop


def names(prefix, value):
    return {f'{prefix}_{s}': f'{value} {s}' for s in ('uz_lat', 'uz_cyr', 'ru', 'en')}


def make_shop(number=0, **extra):
    mall, _ = Mall.objects.get_or_create(name_uz_lat='Mall', defaults={
        **{k: v for k, v in names('name', 'Mall').items() if k != 'name_uz_lat'}, **names('address', 'Street')})
    floor, _ = Floor.objects.get_or_create(mall=mall, number=1, defaults={
        **names('name', 'Floor'), **names('description', 'About'), 'is_published': True})
    category, _ = Category.objects.get_or_create(slug='books', defaults=names('name', 'Books'))
    return Shop.objects.create(
        **names('name', f'Shop{number}'), **names('description', 'Text'),
        slug=f'shop-{number}', floor=floor, category=category, **extra,
    )


def make_item(shop, name='Pen', price=5000, **extra):
    return Item.objects.create(shop=shop, **names('name', name), price=price, **extra)


def buttons(screen):
    return [button for row in screen.rows for button in row]
