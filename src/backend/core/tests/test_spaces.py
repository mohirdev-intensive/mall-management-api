from django.core.exceptions import ValidationError
from django.test import TestCase

from core.models import Floor, Shop, Space, User

from .test_catalog import make_category, make_floor, make_mall, make_shop


class SpaceTests(TestCase):
    """Empty places on the floor map."""

    @classmethod
    def setUpTestData(cls):
        cls.mall = make_mall()
        cls.mall.phone = '+998712000000'
        cls.mall.save()
        cls.floor = make_floor(cls.mall)
        cls.floor.is_published = True
        cls.floor.save()
        cls.category = make_category()
        cls.shop = make_shop(cls.floor, cls.category)
        Shop.objects.filter(pk=cls.shop.pk).update(zone_id='shop-taken', status=Shop.Status.PUBLISHED)

    def spaces(self):
        return self.client.get('/api/v1/floors/').json()[0]['spaces']

    def test_fields_and_phone_fallback(self):
        Space.objects.create(floor=self.floor, zone_id='shop-a', area_m2=45, phone='+998901234567')
        Space.objects.create(floor=self.floor, zone_id='shop-b', status=Space.Status.REPAIR)
        self.assertEqual(self.spaces(), [
            {'zone_id': 'shop-a', 'status': 'for_rent', 'area_m2': 45, 'phone': '+998901234567'},
            {'zone_id': 'shop-b', 'status': 'repair', 'area_m2': None, 'phone': '+998712000000'},
        ])
        self.mall.phone = ''
        self.mall.save()
        self.assertEqual(self.spaces()[1]['phone'], '')

    def test_floor_without_spaces_has_an_empty_list(self):
        self.assertEqual(self.spaces(), [])

    def test_taken_zone_is_left_out_until_the_shop_closes(self):
        # The row can be older than the shop: saved without validation here.
        Space.objects.create(floor=self.floor, zone_id='shop-taken')
        self.assertEqual(self.spaces(), [])
        Shop.objects.filter(pk=self.shop.pk).update(is_active=False)
        self.assertEqual([s['zone_id'] for s in self.spaces()], ['shop-taken'])

    def test_taken_zone_cannot_be_saved(self):
        space = Space(floor=self.floor, zone_id='shop-taken')
        with self.assertRaises(ValidationError):
            space.full_clean()
        Shop.objects.filter(pk=self.shop.pk).update(status=Shop.Status.DRAFT)
        space.full_clean()

    def test_zone_is_unique_per_floor(self):
        Space.objects.create(floor=self.floor, zone_id='shop-a')
        with self.assertRaises(ValidationError):
            Space(floor=self.floor, zone_id='shop-a').full_clean()

    def test_no_query_per_floor(self):
        for number in (7, 8, 9):
            floor = make_floor(self.mall, number=number)
            Floor.objects.filter(pk=floor.pk).update(is_published=True)
            Space.objects.create(floor=floor, zone_id='shop-a')
        with self.assertNumQueries(3):  # floors with their mall, photos, spaces
            self.client.get('/api/v1/floors/')

    def test_mall_admin_manages_spaces_and_tenant_cannot(self):
        admin = User.objects.create_user('malladmin', password='x', role=User.Role.ADMIN)
        tenant = User.objects.create_user('tenant', password='x', role=User.Role.TENANT)
        self.client.force_login(admin)
        self.assertEqual(self.client.get('/admin/core/space/add/').status_code, 200)
        self.client.force_login(tenant)
        self.assertEqual(self.client.get('/tenant/core/space/').status_code, 404)
        self.assertEqual(self.client.get('/admin/core/space/').status_code, 302)
        self.assertFalse(tenant.has_perm('core.view_space'))
