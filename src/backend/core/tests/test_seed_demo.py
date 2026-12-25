import tempfile
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings

from core.models import Item, Shop
from core.tests.test_catalog import make_floor, make_mall


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class SeedDemoTests(TestCase):
    @override_settings(DEBUG=True)
    def test_ten_shops_with_twenty_valid_items_and_no_duplicates_on_rerun(self):
        call_command('seed_demo', stdout=StringIO())
        call_command('seed_demo', stdout=StringIO())

        self.assertEqual(Shop.objects.filter(slug__startswith='demo-').count(), 10)
        self.assertEqual(Item.objects.count(), 200)
        for item in Item.objects.all():
            item.full_clean()
        self.assertEqual(Item.objects.exclude(image='').count(), 50)

    @override_settings(DEBUG=True)
    def test_no_shop_is_put_on_a_hidden_floor(self):
        mall = make_mall()
        make_floor(mall, number=1)  # hidden by default

        call_command('seed_demo', stdout=StringIO())

        self.assertFalse(Shop.objects.filter(floor__is_published=False).exists())

    def test_refuses_to_run_without_debug(self):
        with self.assertRaises(CommandError):
            call_command('seed_demo', stdout=StringIO())
