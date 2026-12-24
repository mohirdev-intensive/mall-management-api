from unittest.mock import patch

from asgiref.sync import async_to_sync
from django.test import SimpleTestCase

from core import bot


class BotDatabaseCallTests(SimpleTestCase):
    def test_old_connections_are_closed_before_and_after_even_on_error(self):
        def broken():
            raise ValueError('boom')

        with patch.object(bot, 'close_old_connections') as close:
            with self.assertRaises(ValueError):
                async_to_sync(bot.db_call(broken))()

        self.assertEqual(close.call_count, 2)
