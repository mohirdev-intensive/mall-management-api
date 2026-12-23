from django.conf import settings
from django.test import SimpleTestCase

from config.redis_url import redis_url


class RedisUrlTests(SimpleTestCase):
    def test_special_characters_in_the_password_are_encoded(self):
        self.assertEqual(redis_url('redis', '6379', 'a@b:c/d#e'), 'redis://:a%40b%3Ac%2Fd%23e@redis:6379/0')

    def test_no_password_means_no_auth_part(self):
        self.assertEqual(redis_url('localhost', '6379', ''), 'redis://localhost:6379/0')

    def test_queue_never_accepts_pickle(self):
        # A pickled job can run any code, so only JSON is allowed.
        self.assertEqual(settings.CELERY_ACCEPT_CONTENT, ['json'])
