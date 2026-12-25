from django.core.exceptions import ValidationError
from django.test import TestCase

from core.models import InstagramPost, Shop

from .test_catalog import make_category, make_floor, make_mall, make_shop


class InstagramApiTests(TestCase):
    """What the video blocks of the site get."""

    @classmethod
    def setUpTestData(cls):
        cls.mall = make_mall()
        floor = make_floor(cls.mall)
        floor.is_published = True
        floor.save()
        cls.shop = make_shop(floor, make_category())
        url = 'https://www.instagram.com/reel/'
        cls.mall_post = InstagramPost.objects.create(mall=cls.mall, url=url + 'mall/', title_uz_lat='Qish')
        cls.shop_video = InstagramPost.objects.create(shop=cls.shop, url=url + 'shop/', kind='video',
                                                      title_uz_lat='Yangi', title_ru='Новое')
        InstagramPost.objects.create(shop=cls.shop, url=url + 'hidden/', is_published=False)

    def urls(self, query=''):
        return {post['url'].split('/')[-2] for post in self.client.get(f'/api/v1/instagram/{query}').json()}

    def test_shop_posts_only_with_scope_all(self):
        self.assertEqual(self.urls(), {'mall'})
        self.assertEqual(self.urls('?scope=all'), {'mall', 'shop'})
        self.assertEqual(self.urls('?scope=all&kind=video'), {'shop'})

    def test_posts_of_a_closed_shop_are_hidden(self):
        Shop.objects.filter(pk=self.shop.pk).update(is_active=False)
        self.assertEqual(self.urls('?scope=all'), {'mall'})

    def test_title_follows_language_with_fallback_and_shop_is_named(self):
        posts = {p['url'].split('/')[-2]: p for p in self.client.get('/api/v1/instagram/?scope=all&lang=ru').json()}
        self.assertEqual(posts['shop']['title'], 'Новое')
        self.assertEqual(posts['mall']['title'], 'Qish')  # no Russian title: uz-lat
        self.assertEqual(posts['shop']['shop']['slug'], self.shop.slug)
        self.assertIsNone(posts['mall']['shop'])
        self.assertIsNone(posts['mall']['cover'])

    def test_scope_all_returns_at_most_12(self):
        for number in range(15):
            InstagramPost.objects.create(mall=self.mall, url=f'https://www.instagram.com/p/{number}/')
        self.assertEqual(len(self.client.get('/api/v1/instagram/?scope=all').json()), 12)

    def test_only_https_instagram_links_are_accepted(self):
        for url in ('https://evil.example/x', 'http://www.instagram.com/reel/x/', 'https://instagram.com.evil.example/'):
            with self.assertRaises(ValidationError):
                InstagramPost(mall=self.mall, url=url).full_clean()
