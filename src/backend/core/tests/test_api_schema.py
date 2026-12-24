"""The OpenAPI schema must stay complete and true. These tests fail when an endpoint changes without its docs."""

import unittest
from pathlib import Path

import yaml
from django.conf import settings
from django.core.cache import cache
from django.test import TestCase, override_settings
from drf_spectacular.drainage import GENERATOR_STATS
from drf_spectacular.generators import SchemaGenerator
from rest_framework.test import APIClient

from core import codes
from core.models import Item, News, User
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop

SCHEMA_FILE = Path(settings.BASE_DIR).parent.parent / 'docs' / 'openapi.yaml'


def build_schema():
    return SchemaGenerator().get_schema(request=None, public=True)


class SchemaCompletenessTests(TestCase):
    def test_generates_without_warnings_and_every_operation_is_described(self):
        GENERATOR_STATS.reset()
        schema = build_schema()

        self.assertFalse(GENERATOR_STATS, 'drf-spectacular reported warnings; see the output above')
        self.assertEqual(sum(len(operations) for operations in schema['paths'].values()), 40)  # endpoints
        for path, operations in schema['paths'].items():
            for method, operation in operations.items():
                for key in ('summary', 'description', 'tags'):
                    self.assertTrue(operation.get(key), f'{method.upper()} {path} has no {key}')

    @unittest.skipUnless(SCHEMA_FILE.exists(), 'docs/ is not part of the Docker image')
    def test_committed_file_is_current(self):
        committed = yaml.safe_load(SCHEMA_FILE.read_text(encoding='utf-8'))
        current = yaml.safe_load(yaml.safe_dump(_plain(build_schema())))

        self.assertEqual(committed, current, 'Run: python manage.py spectacular --file ../../docs/openapi.yaml')


def _plain(value):
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return str(value) if isinstance(value, str) else value


@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class SchemaMatchesAnswersTests(TestCase):
    """The hand-written answer shapes have the same keys as the real answers."""

    def setUp(self):
        cache.clear()
        self.schema = build_schema()
        self.shop = make_shop(self._floor(), make_category(), name='Alpha')
        self.item = Item.objects.create(shop=self.shop, name_uz_lat='A', name_ru='A', price=1000)
        self.buyer = User.objects.create_user(
            username='b', phone='+998901000001', password='Sinov-parol-1', phone_verified=True)
        self.client = APIClient()
        self.client.force_authenticate(self.buyer)

    def _floor(self):
        floor = make_floor(make_mall())
        floor.is_published = True
        floor.save()
        return floor

    def assert_shape(self, schema, value, where):
        if '$ref' in schema:
            schema = self.schema['components']['schemas'][schema['$ref'].rsplit('/', 1)[1]]
        if 'allOf' in schema:
            return self.assert_shape(schema['allOf'][0], value, where)
        if schema.get('type') == 'array':
            for element in value:
                self.assert_shape(schema['items'], element, f'{where}[]')
        elif 'properties' in schema:
            self.assertEqual(set(value), set(schema['properties']), where)
            for key, sub in schema['properties'].items():
                if value[key] is not None:
                    self.assert_shape(sub, value[key], f'{where}.{key}')

    def check(self, method, path, template, code, data=None):
        response = getattr(self.client, method)(f'/api/v1{path}', data, format='json')
        self.assertEqual(response.status_code, code, path)
        answer = self.schema['paths'][f'/api/v1{template}'][method]['responses'][str(code)]
        self.assert_shape(answer['content']['application/json']['schema'], response.json(), f'{method} {path}')
        return response.json()

    def test_shapes(self):
        self.check('get', '/health/', '/health/', 200)
        self.check('get', '/mall/', '/mall/', 200)
        self.check('get', '/categories/', '/categories/', 200)
        News.objects.create(mall=self.shop.floor.mall, title_uz_lat='A', title_ru='A', text_uz_lat='A', text_ru='A')
        self.check('get', '/news/', '/news/', 200)
        self.check('get', '/floors/', '/floors/', 200)
        self.check('get', '/shops/', '/shops/', 200)
        self.check('get', f'/shops/{self.shop.slug}/', '/shops/{slug}/', 200)
        self.check('get', '/auth/me/', '/auth/me/', 200)
        self.check('get', f'/items/{self.item.pk}/', '/items/{id}/', 200)
        self.shop.videos.create(url='https://youtu.be/abc')
        self.check('get', f'/shops/{self.shop.slug}/', '/shops/{slug}/', 200)
        written = self.check('post', '/mall/comments/', '/mall/comments/', 201, {'text': 'Good', 'rating': 5})
        self.check('get', '/mall/comments/', '/mall/comments/', 200)
        self.check('patch', f'/comments/{written["id"]}/', '/comments/{id}/', 200, {'text': 'Better'})
        self.check('patch', '/auth/me/', '/auth/me/', 200, {'name': 'Ali'})
        self.check('post', '/auth/login/', '/auth/login/', 200,
                   {'phone': '+998901000001', 'password': 'Sinov-parol-1'})
        self.check('post', '/cart/items/', '/cart/items/', 201, {'item': str(self.item.pk), 'quantity': 2})
        self.check('get', '/cart/', '/cart/', 200)
        orders = self.check('post', '/cart/checkout/', '/cart/checkout/', 201,
                            {'code': codes.create_code(self.buyer, 'checkout')})
        self.check('get', '/orders/', '/orders/', 200)
        self.check('get', f'/orders/{orders[0]["id"]}/', '/orders/{id}/', 200)
