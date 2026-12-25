from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from core.models import Floor, InstagramPost, Item, Mall, Promotion, Shop
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop


class CatalogApiTests(APITestCase):
    """The public catalog API: what visitors see, search, filters and languages."""

    @classmethod
    def setUpTestData(cls):
        cls.mall = make_mall()
        cls.floor = make_floor(cls.mall, number=1)
        cls.floor.is_published = True
        cls.floor.description_uz_cyr = 'Кийим'
        cls.floor.description_ru = 'Одежда'
        cls.floor.description_en = 'Clothing'
        cls.floor.save()
        cls.hidden_floor = make_floor(cls.mall, number=2)  # not published
        cls.clothing = make_category('clothing')
        cls.cosmetics = make_category('cosmetics')
        cls.shop = make_shop(cls.floor, cls.clothing, name='Nike Store')
        cls.cosmetics_shop = make_shop(cls.floor, cls.cosmetics, name='Beauty Corner')
        cls.hidden_shop = make_shop(cls.floor, cls.clothing, name='Secret Shop')
        cls.hidden_shop.is_active = False
        cls.hidden_shop.save()
        cls.on_hidden_floor = make_shop(cls.hidden_floor, cls.clothing, name='Upstairs Shop')
        Item.objects.create(shop=cls.shop, name_uz_lat='Krossovka', name_ru='Кроссовки', price=500000)
        Item.objects.create(shop=cls.cosmetics_shop, name_uz_lat='Krem', name_ru='Крем', price=60000,
                            price_type=Item.PriceType.FROM)

    def test_mall_endpoint_returns_name_in_requested_language(self):
        response = self.client.get('/api/v1/mall/?lang=ru')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['name'], 'Торговый центр')

    def test_list_shows_only_active_shops_on_published_floors(self):
        response = self.client.get('/api/v1/shops/')

        names = [s['name'] for s in response.json()['results']]
        self.assertIn('Nike Store', names)
        self.assertNotIn('Secret Shop', names)      # inactive
        self.assertNotIn('Upstairs Shop', names)    # floor not published

    def test_list_is_paginated(self):
        response = self.client.get('/api/v1/shops/')

        self.assertIn('results', response.json())
        self.assertIn('count', response.json())

    def test_search_finds_shop_by_name(self):
        response = self.client.get('/api/v1/shops/?q=nike')

        self.assertEqual([s['name'] for s in response.json()['results']], ['Nike Store'])

    def test_search_also_finds_shops_by_product_name(self):
        response = self.client.get('/api/v1/shops/?q=krossovka')

        self.assertEqual([s['name'] for s in response.json()['results']], ['Nike Store'])

    def test_lang_only_searches_only_that_language_field(self):
        # "Кроссовки" exists only in the Russian product name.
        all_languages = self.client.get('/api/v1/shops/?q=Кроссовки&lang=uz-lat')
        ru_only = self.client.get('/api/v1/shops/?q=Кроссовки&lang=uz-lat&lang_only=true')
        ru_checked = self.client.get('/api/v1/shops/?q=Кроссовки&lang=ru&lang_only=true')

        self.assertEqual(len(all_languages.json()['results']), 1)
        self.assertEqual(len(ru_only.json()['results']), 0)   # uz-lat only: no match
        self.assertEqual(len(ru_checked.json()['results']), 1)

    def test_category_filter(self):
        response = self.client.get('/api/v1/shops/?category=cosmetics')

        self.assertEqual([s['name'] for s in response.json()['results']], ['Beauty Corner'])

    def test_floor_filter_and_invalid_floor(self):
        ok = self.client.get('/api/v1/shops/?floor=1')
        bad = self.client.get('/api/v1/shops/?floor=abc')

        self.assertEqual(ok.status_code, 200)
        self.assertEqual(len(ok.json()['results']), 2)
        self.assertEqual(bad.status_code, 400)

    def test_empty_language_field_falls_back_to_uz_lat(self):
        # Product name_en is empty, so the English page shows the uz-lat name.
        response = self.client.get('/api/v1/shops/nike-store/?lang=en')

        self.assertEqual([i['name'] for i in response.json()['items']], ['Krossovka'])

    def test_detail_by_slug_returns_items_and_description(self):
        response = self.client.get('/api/v1/shops/nike-store/?lang=en')

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body['description'], 'Description')
        self.assertEqual([i['name'] for i in body['items']], ['Krossovka'])
        self.assertEqual(body['floor']['number'], 1)

    def test_detail_of_hidden_shop_is_404(self):
        response = self.client.get('/api/v1/shops/secret-shop/')

        self.assertEqual(response.status_code, 404)

    def test_detail_contains_only_running_promotions(self):
        now = timezone.now()
        Promotion.objects.create(
            shop=self.shop, title_uz_lat='Running', title_uz_cyr='R', title_ru='R', title_en='Running',
            starts_at=now - timedelta(days=1), ends_at=now + timedelta(days=1),
        )
        Promotion.objects.create(
            shop=self.shop, title_uz_lat='Old', title_uz_cyr='O', title_ru='O', title_en='Old',
            starts_at=now - timedelta(days=9), ends_at=now - timedelta(days=2),
        )

        response = self.client.get('/api/v1/shops/nike-store/?lang=en')

        self.assertEqual([p['title'] for p in response.json()['promotions']], ['Running'])

    def test_floors_endpoint_hides_unpublished_floors(self):
        response = self.client.get('/api/v1/floors/?lang=ru')

        self.assertEqual([f['number'] for f in response.json()], [1])
        self.assertEqual(response.json()[0]['description'], 'Одежда')

    def test_categories_endpoint_lists_all_categories(self):
        response = self.client.get('/api/v1/categories/?lang=en')

        self.assertEqual({c['slug'] for c in response.json()}, {'clothing', 'cosmetics'})

    def test_detail_shows_only_published_instagram_posts(self):
        InstagramPost.objects.create(shop=self.shop, url='https://www.instagram.com/p/shown/')
        InstagramPost.objects.create(shop=self.shop, url='https://www.instagram.com/p/hidden/', is_published=False)

        response = self.client.get('/api/v1/shops/nike-store/')

        self.assertEqual([p['url'] for p in response.json()['instagram_posts']],
                         ['https://www.instagram.com/p/shown/'])
