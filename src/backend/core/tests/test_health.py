from unittest import mock

from django.conf import settings
from django.test import TestCase, override_settings
from rest_framework.test import APIClient


class HealthEndpointTests(TestCase):
    """GET /api/v1/health/ is what deploys and monitoring check (AGENTS.md section 5, Phase 5)."""

    def setUp(self):
        self.client = APIClient()

    def test_returns_200_with_version_when_database_works(self):
        response = self.client.get('/api/v1/health/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')
        self.assertEqual(response.json()['database'], 'ok')
        # The version must come from the VERSION file, not be typed in twice.
        self.assertEqual(response.json()['version'], settings.APP_VERSION)

    def test_returns_503_when_database_fails(self):
        with mock.patch('core.views.connection.cursor', side_effect=Exception('db down')):
            response = self.client.get('/api/v1/health/')

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()['status'], 'error')
        self.assertEqual(response.json()['database'], 'error')

    def test_only_get_is_allowed(self):
        response = self.client.post('/api/v1/health/')

        self.assertEqual(response.status_code, 405)


@override_settings(CORS_ALLOWED_ORIGINS=['https://mall.netlify.app'])
class CorsTests(TestCase):
    """The Netlify frontend is on another origin, so only listed origins may read the API."""

    def setUp(self):
        self.client = APIClient()

    def test_listed_frontend_origin_gets_cors_header(self):
        response = self.client.get('/api/v1/health/', HTTP_ORIGIN='https://mall.netlify.app')

        self.assertEqual(response['Access-Control-Allow-Origin'], 'https://mall.netlify.app')

    def test_unlisted_origin_gets_no_cors_header(self):
        response = self.client.get('/api/v1/health/', HTTP_ORIGIN='https://evil.example')

        self.assertNotIn('Access-Control-Allow-Origin', response)

    def test_listed_origin_may_send_cookies(self):
        # Without this header the browser drops the session cookie on login and cart calls.
        response = self.client.get('/api/v1/health/', HTTP_ORIGIN='https://mall.netlify.app')

        self.assertEqual(response['Access-Control-Allow-Credentials'], 'true')
