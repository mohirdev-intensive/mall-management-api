from django.db.models import Exists, OuterRef, Prefetch, Q
from django.utils import timezone
from rest_framework import generics, filters
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Floor, InstagramPost, Mall, News, Promotion, Shop, Space
from .serializers import (
    LANGUAGE_SUFFIX,
    CategorySerializer,
    FloorSerializer,
    InstagramPostSerializer,
    MallSerializer,
    NewsSerializer,
    PromotionSerializer,
    ShopDetailSerializer,
    ShopListSerializer,
    DEFAULT_LANGUAGE,
)

# Fields searched by language. Used for the "search in one language only" checkbox.
SHOP_NAME_FIELDS = {lang: [f'name_{s}', f'items__name_{s}'] for lang, s in LANGUAGE_SUFFIX.items()}
ALL_LANGUAGE_NAME_FIELDS = [f for fields in SHOP_NAME_FIELDS.values() for f in fields]


class MallView(APIView):
    """GET /api/v1/mall/ — the mall itself (one row)."""

    def get(self, request):
        mall = Mall.objects.first()
        if mall is None:
            raise NotFound('The mall is not set up yet.')
        return Response(MallSerializer(mall, context={'request': request}).data)


class CategoryListView(generics.ListAPIView):
    """GET /api/v1/categories/ — for the category filter."""

    serializer_class = CategorySerializer
    pagination_class = None

    def get_queryset(self):
        return Category.objects.all()


class FloorListView(generics.ListAPIView):
    """GET /api/v1/floors/ — only floors whose map is published."""

    serializer_class = FloorSerializer
    pagination_class = None

    def get_queryset(self):
        # A zone taken by a shop the site shows is not empty, even if a space row is still there.
        taken = Shop.objects.filter(
            floor=OuterRef('floor'), zone_id=OuterRef('zone_id'), status=Shop.Status.PUBLISHED, is_active=True,
        )
        return (
            Floor.objects.filter(is_published=True)
            .select_related('mall')  # its phone is the fallback for a space without one
            .prefetch_related('photos', Prefetch('spaces', queryset=Space.objects.filter(~Exists(taken))))
        )


class ShopPagination(PageNumberPagination):
    """20 by default; the map asks for a whole floor at once."""

    page_size_query_param = 'page_size'
    max_page_size = 100


class ShopListView(generics.ListAPIView):
    """GET /api/v1/shops/ — search and filters.

    Query parameters:
    - q: text to search in shop names and product names (all 4 languages).
    - lang: uz-lat, uz-cyr, ru or en. Used for the displayed text.
    - lang_only=true: search only in the field of the chosen language (the checkbox).
    - category: category slug. floor: floor number. featured=true: the mall's chosen shops.
    - page_size: 20 by default, at most 100.
    """

    serializer_class = ShopListSerializer
    pagination_class = ShopPagination
    filter_backends = [filters.OrderingFilter]
    ordering = ['name_uz_lat']

    def get_queryset(self):
        qs = (
            Shop.objects.filter(is_active=True, status=Shop.Status.PUBLISHED, floor__is_published=True)
            .select_related('floor', 'category')
            .prefetch_related('photos')
        )
        params = self.request.query_params

        text = params.get('q', '').strip()
        if text:
            lang = params.get('lang', DEFAULT_LANGUAGE)
            if params.get('lang_only') == 'true' and lang in SHOP_NAME_FIELDS:
                fields = SHOP_NAME_FIELDS[lang]
            else:
                fields = ALL_LANGUAGE_NAME_FIELDS
            query = Q()
            for field in fields:
                query |= Q(**{f'{field}__icontains': text})
            qs = qs.filter(query).distinct()

        category = params.get('category')
        if category:
            qs = qs.filter(category__slug=category)

        if params.get('featured') == 'true':
            qs = qs.filter(is_featured=True)

        floor = params.get('floor')
        if floor:
            if not floor.lstrip('-').isdigit():
                raise ValidationError({'floor': 'Floor must be a number.'})
            qs = qs.filter(floor__number=int(floor))

        return qs


class ShopDetailView(generics.RetrieveAPIView):
    """GET /api/v1/shops/<slug>/ — one shop with its products, promotions and posts."""

    serializer_class = ShopDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return (
            Shop.objects.filter(is_active=True, status=Shop.Status.PUBLISHED, floor__is_published=True)
            .select_related('floor', 'category')
            .prefetch_related(
                'photos', 'items',
                Prefetch('instagram_posts', queryset=InstagramPost.objects.filter(is_published=True)),
            )
        )


class PromotionListView(generics.ListAPIView):
    """GET /api/v1/promotions/ — running promotions only, newest first."""

    serializer_class = PromotionSerializer

    def get_queryset(self):
        qs = Promotion.objects.active().select_related('shop').filter(shop__is_active=True)
        return qs


class InstagramPostListView(generics.ListAPIView):
    """GET /api/v1/instagram/ — posts and videos for the home page.

    Without parameters: the mall's own. ?scope=all: the mall's and the visible shops', at most 12.
    ?kind=video: videos only.
    """

    serializer_class = InstagramPostSerializer
    pagination_class = None

    def get_queryset(self):
        params = self.request.query_params
        qs = InstagramPost.objects.filter(is_published=True).select_related('shop')
        if params.get('kind') == InstagramPost.Kind.VIDEO:
            qs = qs.filter(kind=InstagramPost.Kind.VIDEO)
        if params.get('scope') != 'all':
            return qs.filter(mall__isnull=False)
        visible_shop = Q(shop__is_active=True, shop__status=Shop.Status.PUBLISHED, shop__floor__is_published=True)
        return qs.filter(Q(mall__isnull=False) | visible_shop)[:12]


class NewsListView(generics.ListAPIView):
    """GET /api/v1/news/ — the mall's news, newest first."""

    serializer_class = NewsSerializer

    def get_queryset(self):
        return News.objects.filter(is_published=True, published_at__lte=timezone.now()).order_by('-published_at', 'pk')
