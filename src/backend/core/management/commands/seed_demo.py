"""Demo data: 10 shops (goods and services) with 20 items each. Safe to run again.

    python manage.py seed_demo

All names and prices are invented. Shops get the slug prefix "demo-", so they are easy to find.
"""

from datetime import time
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from PIL import Image

from core.models import Category, Floor, InstagramPost, Item, Mall, Shop

from ._demo_data import CATEGORIES, FLOORS, SHOPS

_PAIRS = [
    ("o'", 'ў'), ("g'", 'ғ'), ('sh', 'ш'), ('ch', 'ч'), ('yo', 'ё'), ('yu', 'ю'), ('ya', 'я'), ('ye', 'е'),
    ('a', 'а'), ('b', 'б'), ('c', 'с'), ('d', 'д'), ('e', 'е'), ('f', 'ф'), ('g', 'г'), ('h', 'ҳ'), ('i', 'и'),
    ('j', 'ж'), ('k', 'к'), ('l', 'л'), ('m', 'м'), ('n', 'н'), ('o', 'о'), ('p', 'п'), ('q', 'қ'), ('r', 'р'),
    ('s', 'с'), ('t', 'т'), ('u', 'у'), ('v', 'в'), ('w', 'в'), ('x', 'х'), ('y', 'й'), ('z', 'з'), ("'", 'ъ'),
]


def to_cyrillic(text):
    """Rough Latin-to-Cyrillic for demo names only; real content is typed by people."""
    out, i = [], 0
    while i < len(text):
        for latin, cyrillic in _PAIRS:
            if text[i:i + len(latin)].lower() == latin:
                out.append(cyrillic.upper() if text[i].isupper() else cyrillic)
                i += len(latin)
                break
        else:
            out.append(text[i])
            i += 1
    return ''.join(out)


def four(prefix, uz, ru, en):
    return {f'{prefix}_uz_lat': uz, f'{prefix}_uz_cyr': to_cyrillic(uz), f'{prefix}_ru': ru, f'{prefix}_en': en}


def demo_picture(number):
    buffer = BytesIO()
    color = (80 + number * 37 % 150, 90 + number * 71 % 140, 110 + number * 13 % 120)
    Image.new('RGB', (400, 400), color).save(buffer, 'PNG')
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = 'Fill the database with 10 demo shops and 200 items.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Run even when DEBUG is off.')

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG and not options['force']:
            raise CommandError('DEBUG is off: this looks like production. Use --force if you mean it.')

        mall = Mall.objects.first() or Mall.objects.create(
            **four('name', 'DEMO Savdo markazi', 'ДЕМО Торговый центр', 'DEMO Mall'),
            **four('address', 'Toshkent shahri', 'город Ташкент', 'Tashkent'),
        )
        floors = {}
        for number, (uz, ru, en) in FLOORS.items():
            floors[number], _ = Floor.objects.get_or_create(
                mall=mall, number=number,
                defaults={**four('name', uz, ru, en), **four('description', uz, ru, en),
                          'order': number, 'is_published': True},
            )
        # A floor stays hidden until its map is ready, so demo shops never go to a hidden one.
        visible = next(floor for floor in floors.values() if floor.is_published)
        categories = {}
        for slug, (uz, ru, en) in CATEGORIES.items():
            categories[slug], _ = Category.objects.get_or_create(slug=slug, defaults=four('name', uz, ru, en))

        new_shops = new_items = 0
        for data in SHOPS:
            shop, created = Shop.objects.get_or_create(
                slug=data['slug'],
                defaults={
                    **four('name', *data['name']), **four('description', *data['about']),
                    'floor': floors[data['floor']] if floors[data['floor']].is_published else visible,
                    'category': categories[data['category']],
                    'opens_at': time(10, 0), 'closes_at': time(22, 0),
                },
            )
            new_shops += created
            for position, (uz, ru, en, price) in enumerate(data['items']):
                price_type = Item.PriceType.FIXED
                if price is None:
                    price_type = Item.PriceType.ASK
                elif data['kind'] == Item.Kind.SERVICE and position % 3 == 0:
                    price_type = Item.PriceType.FROM
                sold_out = data['kind'] == Item.Kind.PRODUCT and position == 19
                item, created = Item.objects.get_or_create(
                    shop=shop, name_uz_lat=uz,
                    defaults={
                        **four('name', uz, ru, en), 'kind': data['kind'], 'price_type': price_type, 'price': price,
                        'sellable_quantity': 0 if sold_out else (5 + position if data['kind'] == Item.Kind.PRODUCT else None),
                        'is_available': not sold_out,
                    },
                )
                new_items += created
                # Every fourth item gets a plain demo picture, so the site shows both cases.
                if position % 4 == 0 and not item.image:
                    item.image.save(f'demo-{item.pk.hex}.png', demo_picture(position))
        # Demo videos without a cover: covers are uploaded in the admin.
        owners = [{'mall': mall}] + [{'shop': shop} for shop in Shop.objects.filter(slug__startswith='demo-')[:2]]
        for position, owner in enumerate(owners):
            uz, ru, en = 'Demo video', 'Демо видео', 'Demo video'
            InstagramPost.objects.get_or_create(
                url=f'https://www.instagram.com/reel/demo-{position + 1}/',
                defaults={**owner, **four('title', uz, ru, en), 'kind': InstagramPost.Kind.VIDEO},
            )

        self.stdout.write(f'Added {new_shops} shops and {new_items} items.')
