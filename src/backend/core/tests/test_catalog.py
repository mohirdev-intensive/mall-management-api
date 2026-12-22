from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from core.models import (
    Category,
    Floor,
    InstagramPost,
    Item,
    Mall,
    Promotion,
    Shop,
    User,
)


def make_mall():
    return Mall.objects.create(
        name_uz_lat='Savdo markazi', name_uz_cyr='Савдо маркази', name_ru='Торговый центр', name_en='Mall',
        address_uz_lat='Toshkent', address_uz_cyr='Тошкент', address_ru='Ташкент', address_en='Tashkent',
    )


def make_floor(mall, number=1):
    return Floor.objects.create(
        mall=mall, number=number,
        name_uz_lat=f'{number}-qavat', name_uz_cyr=f'{number}-қават', name_ru=f'{number} этаж', name_en=f'Floor {number}',
    )


def make_category(slug='clothing'):
    return Category.objects.create(
        slug=slug, name_uz_lat='Kiyim', name_uz_cyr='Кийим', name_ru='Одежда', name_en='Clothing',
    )


def make_shop(floor, category, name='Demo shop'):
    return Shop.objects.create(
        name_uz_lat=name, name_uz_cyr=name, name_ru=name, name_en=name,
        description_uz_lat='Tavsif', description_uz_cyr='Тавсиф', description_ru='Описание', description_en='Description',
        floor=floor, category=category,
    )


class MallAndFloorTests(TestCase):
    def test_floor_number_is_unique_per_mall(self):
        mall = make_mall()
        make_floor(mall, number=1)

        with self.assertRaises(Exception):
            make_floor(mall, number=1)

    def test_floor_is_hidden_until_published(self):
        floor = make_floor(make_mall())

        self.assertFalse(floor.is_published)

    def test_str_shows_names(self):
        mall = make_mall()

        self.assertEqual(str(mall), 'Savdo markazi')
        self.assertEqual(str(make_floor(mall, 2)), '2-qavat')


class ShopTests(TestCase):
    def test_slug_is_made_from_english_name(self):
        shop = make_shop(make_floor(make_mall()), make_category(), name='Nike Store')

        self.assertEqual(shop.slug, 'nike-store')

    def test_shop_is_published_and_active_by_default(self):
        shop = make_shop(make_floor(make_mall()), make_category())

        self.assertEqual(shop.status, Shop.Status.PUBLISHED)
        self.assertTrue(shop.is_active)

    def test_tenants_are_linked_many_to_many(self):
        shop = make_shop(make_floor(make_mall()), make_category())
        tenant = User.objects.create_user(username='t1', password='x-test-pass-123', role=User.Role.TENANT)
        shop.tenants.add(tenant)

        self.assertEqual(list(tenant.shops.all()), [shop])

    def test_shop_photos_are_many_per_shop(self):
        # Photos are stored in a separate table, so one shop can have many of them.
        from core.models import ShopPhoto

        shop = make_shop(make_floor(make_mall()), make_category())
        ShopPhoto.objects.create(shop=shop, image='shops/photos/a.jpg')
        ShopPhoto.objects.create(shop=shop, image='shops/photos/b.jpg')

        self.assertEqual(shop.photos.count(), 2)


class ItemTests(TestCase):
    def setUp(self):
        self.shop = make_shop(make_floor(make_mall()), make_category())

    def test_fixed_price_needs_a_price(self):
        item = Item(shop=self.shop, name_uz_lat='Ko‘ylak', name_ru='Рубашка', price_type=Item.PriceType.FIXED)

        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_ask_the_shop_must_not_have_a_price(self):
        item = Item(shop=self.shop, name_uz_lat='Maslahat', name_ru='Консультация',
                    price_type=Item.PriceType.ASK, price=5000)

        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_ask_the_shop_without_price_is_valid(self):
        item = Item(shop=self.shop, name_uz_lat='Maslahat', name_ru='Консультация',
                    price_type=Item.PriceType.ASK)

        item.full_clean()  # does not raise

    def test_price_is_whole_sums(self):
        item = Item.objects.create(shop=self.shop, name_uz_lat='Non', name_ru='Хлеб', price=4500)

        self.assertIsInstance(item.price, int)
        self.assertNotIsInstance(item.price, Decimal)


class PromotionTests(TestCase):
    def setUp(self):
        self.shop = make_shop(make_floor(make_mall()), make_category())
        self.now = timezone.now()

    def make_promotion(self, **overrides):
        values = dict(
            shop=self.shop,
            title_uz_lat='Yozgi chegirma', title_uz_cyr='Ёзги чегирма', title_ru='Летняя скидка', title_en='Summer sale',
            starts_at=self.now - timedelta(days=1),
            ends_at=self.now + timedelta(days=1),
        )
        values.update(overrides)
        return Promotion.objects.create(**values)

    def test_expired_promotion_is_not_active(self):
        self.make_promotion(starts_at=self.now - timedelta(days=5), ends_at=self.now - timedelta(days=1))

        self.assertEqual(Promotion.objects.active().count(), 0)

    def test_future_promotion_is_not_active_yet(self):
        self.make_promotion(starts_at=self.now + timedelta(days=1), ends_at=self.now + timedelta(days=2))

        self.assertEqual(Promotion.objects.active().count(), 0)

    def test_running_published_promotion_is_active(self):
        promotion = self.make_promotion()

        self.assertEqual(list(Promotion.objects.active()), [promotion])

    def test_draft_promotion_is_not_active(self):
        self.make_promotion(status=Promotion.Status.DRAFT)

        self.assertEqual(Promotion.objects.active().count(), 0)

    def test_end_must_be_after_start(self):
        promotion = self.make_promotion(starts_at=self.now, ends_at=self.now - timedelta(hours=1))

        with self.assertRaises(ValidationError):
            promotion.full_clean()

    def test_discount_percent_is_between_1_and_100(self):
        promotion = self.make_promotion(discount_percent=150)

        with self.assertRaises(ValidationError):
            promotion.full_clean()

    def test_channel_sent_at_is_empty_until_posted(self):
        promotion = self.make_promotion()

        self.assertIsNone(promotion.channel_sent_at)


class InstagramPostTests(TestCase):
    def test_post_belongs_to_mall_or_shop_not_both_and_not_none(self):
        mall = make_mall()
        shop = make_shop(make_floor(mall), make_category())

        both = InstagramPost(mall=mall, shop=shop, url='https://www.instagram.com/p/a/')
        with self.assertRaises(ValidationError):
            both.clean()

        neither = InstagramPost(url='https://www.instagram.com/p/b/')
        with self.assertRaises(ValidationError):
            neither.clean()

        mall_post = InstagramPost(mall=mall, url='https://www.instagram.com/p/c/')
        mall_post.clean()  # does not raise


class DecisionRulesTests(TestCase):
    """Rules the developer confirmed on 2026-12-22."""

    def test_floor_description_is_required_in_all_four_languages(self):
        mall = make_mall()
        floor = Floor(mall=mall, number=5, name_uz_lat='5', name_uz_cyr='5', name_ru='5', name_en='5')

        with self.assertRaises(ValidationError) as ctx:
            floor.full_clean()

        for field in ('description_uz_lat', 'description_uz_cyr', 'description_ru', 'description_en'):
            self.assertIn(field, ctx.exception.message_dict)

    def test_sellable_quantity_can_be_left_empty(self):
        shop = make_shop(make_floor(make_mall()), make_category())
        item = Item(shop=shop, name_uz_lat='Non', name_ru='Хлеб', price=4500)

        item.full_clean()  # does not raise: the shop has not set a count yet

    def test_zero_sellable_quantity_must_mark_item_unavailable(self):
        shop = make_shop(make_floor(make_mall()), make_category())
        item = Item(shop=shop, name_uz_lat='Non', name_ru='Хлеб', price=4500, sellable_quantity=0, is_available=True)

        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_promotion_form_rejects_items_from_another_shop(self):
        from core.admin import PromotionAdminForm

        mall = make_mall()
        floor = make_floor(mall)
        category = make_category()
        shop_a = make_shop(floor, category, name='A')
        shop_b = make_shop(floor, category, name='B')
        foreign_item = Item.objects.create(shop=shop_b, name_uz_lat='Foreign', name_ru='Чужой', price=1)
        now = timezone.now()
        form = PromotionAdminForm(data={
            'shop': shop_a.pk,
            'items': [foreign_item.pk],
            'title_uz_lat': 'x', 'title_uz_cyr': 'x', 'title_ru': 'x', 'title_en': 'x',
            'starts_at': (now - timedelta(days=1)).strftime('%Y-%m-%d %H:%M'),
            'ends_at': (now + timedelta(days=1)).strftime('%Y-%m-%d %H:%M'),
            'status': 'published',
            'is_pinned': False,
        })

        self.assertFalse(form.is_valid())
        self.assertIn('items', form.errors)
