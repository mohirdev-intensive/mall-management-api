import tempfile
import uuid

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from core.models import Commentary, Order, OrderItem, User, Video

from .bot_data import make_item, make_shop

MP4 = b'\x00\x00\x00\x18ftypmp42' + b'\x00' * 20


class VideoRuleTests(TestCase):
    def setUp(self):
        self.shop = make_shop(1)
        self.item = make_item(self.shop)

    def errors(self, **fields):
        try:
            Video(**fields).full_clean()
        except ValidationError as error:
            return error
        return None

    def test_a_file_or_a_link_for_one_target(self):
        self.assertIsNone(self.errors(shop=self.shop, url='https://www.youtube.com/watch?v=1'))
        self.assertIsNone(self.errors(item=self.item, file=SimpleUploadedFile('a.mp4', MP4)))
        self.assertIsNotNone(self.errors(shop=self.shop))
        self.assertIsNotNone(self.errors(shop=self.shop, url='https://youtu.be/1', file=SimpleUploadedFile('a.mp4', MP4)))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Video.objects.create(shop=self.shop, item=self.item, url='https://youtu.be/1')

    def test_bad_links_and_files_are_refused(self):
        for url in ('http://youtube.com/x', 'https://youtube.com.evil.example/x', 'javascript:alert(1)'):
            self.assertIsNotNone(self.errors(shop=self.shop, url=url), url)
        for name, content in (('a.avi', MP4), ('a.mp4', b'<html>not a video</html>')):
            self.assertIsNotNone(self.errors(shop=self.shop, file=SimpleUploadedFile(name, content)), name)

    def test_only_published_videos_are_in_the_answers(self):
        self.shop.videos.create(url='https://youtu.be/shown', title_uz_lat='Tur')
        self.shop.videos.create(url='https://youtu.be/hidden', is_published=False)
        videos = self.client.get(f'/api/v1/shops/{self.shop.slug}/?lang=ru').json()['videos']
        self.assertEqual([(v['title'], v['url'], v['file']) for v in videos], [('Tur', 'https://youtu.be/shown', None)])

    def test_tenant_uploads_a_video_for_own_item_only(self):
        tenant = User.objects.create(username='t', role=User.Role.TENANT)
        self.shop.tenants.add(tenant)
        other = make_item(make_shop(2))
        self.client.force_login(tenant)
        own = reverse('tenant_admin:core_item_change', args=[self.item.pk])
        self.assertContains(self.client.get(own), 'videos-TOTAL_FORMS')
        response = self.client.get(reverse('tenant_admin:core_item_change', args=[other.pk]))
        self.assertNotEqual(response.status_code, 200)


class CommentaryTests(TestCase):
    def setUp(self):
        cache.clear()
        self.shop = make_shop(1)
        self.item = make_item(self.shop)
        self.url = f'/api/v1/shops/{self.shop.slug}/comments/'
        self.user = self.person('a', first_name='Ali')

    def person(self, name, **extra):
        return User.objects.create(username=name, phone=f'+99890{uuid.uuid4().int % 10**7:07d}',
                                   phone_verified=True, **extra)

    def client_for(self, user=None):
        client = APIClient()
        if user:
            client.force_authenticate(user)
        return client

    def write(self, user=None, url=None, **data):
        return self.client_for(user or self.user).post(url or self.url, {'text': 'Nice', **data}, format='json')

    def finish_order(self, user):
        order = Order.objects.create(number=uuid.uuid4().hex[:8], user=user, shop=self.shop, status='done')
        OrderItem.objects.create(order=order, item=self.item, name_uz_lat='Pen', price_type='fixed')

    def test_anyone_reads_but_only_verified_users_write(self):
        self.assertEqual(self.write().status_code, 201)
        answer = self.client_for().get(self.url).json()['results'][0]
        self.assertEqual((answer['author'], answer['is_mine']), ('Ali', False))
        self.assertNotIn(self.user.phone, str(answer))
        self.assertEqual(self.client_for().post(self.url, {'text': 'x'}).status_code, 401)
        stranger = User.objects.create(username='u', phone='+998900000001')
        self.assertEqual(self.write(stranger).status_code, 403)

    def test_stars_need_a_finished_order_and_only_once(self):
        self.assertEqual(self.write(rating=5).status_code, 400)
        self.finish_order(self.user)
        first = self.write(rating=4)
        self.assertEqual((first.status_code, first.json()['is_buyer']), (201, True))
        self.assertEqual(self.write(rating=1).status_code, 400)
        self.assertEqual(self.write(rating=5, url=f'/api/v1/items/{self.item.pk}/comments/').status_code, 201)
        self.assertEqual(self.write().status_code, 201)  # words without stars are not limited to one
        shop = self.client_for().get(f'/api/v1/shops/{self.shop.slug}/').json()
        self.assertEqual(shop['rating'], {'average': 4.0, 'count': 2})

    def test_only_the_author_changes_and_hidden_ones_are_frozen(self):
        pk = self.write().json()['id']
        url = f'/api/v1/comments/{pk}/'
        self.assertEqual(self.client_for(self.person('b')).delete(url).status_code, 404)
        Commentary.objects.filter(pk=pk).update(reply='Thanks')
        changed = self.client_for(self.user).patch(url, {'text': 'Bad'}, format='json').json()
        self.assertEqual((changed['text'], changed['reply']), ('Bad', ''))
        Commentary.objects.filter(pk=pk).update(is_hidden=True)
        self.assertEqual(self.client_for(self.user).delete(url).status_code, 404)
        self.assertEqual(self.client_for().get(self.url).json()['count'], 0)

    def test_hidden_shop_has_no_comments_page_and_writing_is_limited(self):
        codes = [self.write().status_code for _ in range(6)]
        self.assertEqual(codes, [201] * 5 + [429])
        self.assertEqual(self.client_for(self.user).get(self.url).status_code, 200)
        self.shop.is_active = False
        self.shop.save()
        self.assertEqual(self.client_for().get(self.url).status_code, 404)

    def test_tenant_replies_to_own_shop_only_and_cannot_hide(self):
        self.write()
        other = make_shop(2)
        Commentary.objects.create(author=self.user, shop=other, text='Other shop')
        tenant = User.objects.create(username='t', role=User.Role.TENANT)
        self.shop.tenants.add(tenant)
        self.client.force_login(tenant)
        page = self.client.get(reverse('tenant_admin:core_commentary_changelist'))
        self.assertContains(page, 'Nice')
        self.assertNotContains(page, 'Other shop')
        mine = Commentary.objects.get(shop=self.shop)
        self.client.post(reverse('tenant_admin:core_commentary_change', args=[mine.pk]),
                         {'reply': 'Thank you', 'is_hidden': 'on'})
        mine.refresh_from_db()
        self.assertEqual((mine.reply, mine.is_hidden, mine.text), ('Thank you', False, 'Nice'))
        self.assertIsNotNone(mine.replied_at)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class AdminUploadTests(TestCase):
    def setUp(self):
        self.shop = make_shop(1)
        tenant = User.objects.create(username='t', role=User.Role.TENANT)
        self.shop.tenants.add(tenant)
        self.client.force_login(tenant)

    def form_data(self, url):
        """The values of the change page as a browser would send them back."""
        page = self.client.get(url)
        forms = [page.context['adminform'].form]
        for inline in page.context['inline_admin_formsets']:
            forms += [inline.formset.management_form, *inline.formset.forms]
        data = {}
        for form in forms:
            for name in form.fields:
                value = form[name].value()
                if value is not None and value is not False and not hasattr(value, 'url'):
                    data[form.add_prefix(name)] = value
        return data

    def test_tenant_uploads_a_video_for_a_shop(self):
        url = reverse('tenant_admin:core_shop_change', args=[self.shop.pk])
        data = self.form_data(url)
        data['videos-TOTAL_FORMS'] = 1
        data.update({'videos-0-file': SimpleUploadedFile('tour.mp4', MP4), 'videos-0-order': 0,
                     'videos-0-is_published': 'on', 'videos-0-shop': self.shop.pk})

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 302, getattr(response, 'context', None) and response.context['errors'])
        video = self.shop.videos.get()
        self.assertTrue(video.file.name.startswith('videos/tour'))
        answer = self.client.get(f'/api/v1/shops/{self.shop.slug}/').json()['videos'][0]
        self.assertIn('/media/videos/tour', answer['file'])
        self.assertEqual(self.client.post(url, self.form_data(url)).status_code, 302)  # saving again keeps it
