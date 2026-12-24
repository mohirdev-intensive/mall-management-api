import uuid

from django.test import TestCase, override_settings

from core import bot, bot_catalog
from core.bot_screen import PAGE_SIZE

from .bot_data import buttons, make_item, make_shop


class CatalogScreenTests(TestCase):
    def setUp(self):
        self.shop = make_shop(1)
        self.item = make_item(self.shop, 'Notebook', price=12000)

    def test_category_shop_item_path_in_the_chosen_language(self):
        category = buttons(bot_catalog.categories('ru'))[0]
        self.assertEqual(category.label, 'Books ru')
        shop = buttons(bot.build_screen(category.data, 'ru')[0])[0]
        self.assertEqual(shop.label, 'Shop1 ru')
        card = bot.build_screen(shop.data, 'ru')[0]
        item = buttons(bot.build_screen(buttons(card)[0].data, 'ru')[0])[0]
        self.assertIn('12 000 сум', item.label)
        self.assertIn('Notebook ru', bot.build_screen(item.data, 'ru')[0].text)

    def test_hidden_shop_and_its_items_are_not_reachable(self):
        self.shop.is_active = False
        self.shop.save()
        self.assertEqual(buttons(bot_catalog.category_shops('uz-lat', self.shop.category_id))[0].data, 'cats:0')
        for screen in (bot_catalog.shop_card('uz-lat', self.shop.pk), bot_catalog.item_card('uz-lat', self.item.pk)):
            self.assertIn('Topilmadi', screen.text)

    def test_pages(self):
        for number in range(2, PAGE_SIZE + 2):
            make_shop(number)
        first = bot_catalog.category_shops('en', self.shop.category_id)
        following = next(b for b in buttons(first) if b.label == '▶️')
        second = bot.build_screen(following.data, 'en')[0]
        self.assertEqual(len([b for b in buttons(second) if b.data.startswith('shop:')]), 1)

    def test_search_by_item_name_in_another_language(self):
        screen = bot_catalog.search('en', 'notebook ru')
        self.assertEqual(buttons(screen)[0].data, f'shop:{self.shop.pk.hex}')
        self.assertIn('Nothing found', bot_catalog.search('en', 'zzz').text)

    def test_unknown_or_broken_button_data(self):
        for data in ('x', 'shop:bad', 'cat:', f'items:{uuid.uuid4().hex}'):
            screen, notice = bot.build_screen(data, 'en')
            self.assertIn('Not found', screen.text if screen else notice)

    def test_callback_data_fits_telegram_limit(self):
        for screen in (bot_catalog.categories('en'), bot_catalog.shop_items('en', self.shop.pk),
                       bot_catalog.shop_card('en', self.shop.pk)):
            self.assertTrue(all(len(b.data.encode()) <= 64 for b in buttons(screen)))

    def test_site_button_only_for_a_public_https_address(self):
        with override_settings(FRONTEND_URL='http://localhost:5173'):
            self.assertFalse(any(b.url for b in buttons(bot_catalog.shop_card('en', self.shop.pk))))
        with override_settings(FRONTEND_URL='https://mall.example.com/'):
            urls = [b.url for b in buttons(bot_catalog.shop_card('en', self.shop.pk)) if b.url]
        self.assertEqual(urls, ['https://mall.example.com/shops/shop-1?lang=en'])


class ThrottleTests(TestCase):
    def test_limit_per_person_and_window(self):
        throttle = bot.Throttle()
        self.assertTrue(all(throttle.allows(1, now=0) for _ in range(throttle.LIMIT)))
        self.assertFalse(throttle.allows(1, now=1))
        self.assertTrue(throttle.allows(2, now=1))
        self.assertTrue(throttle.allows(1, now=throttle.SECONDS + 1))
