from django.db.models import Avg, Count
from rest_framework import serializers

from .models import (
    Category,
    Floor,
    FloorPhoto,
    InstagramPost,
    Item,
    Mall,
    News,
    Promotion,
    Shop,
)

# Languages the site supports. The value is the ?lang= query parameter.
LANGUAGE_SUFFIX = {
    'uz-lat': 'uz_lat',
    'uz-cyr': 'uz_cyr',
    'ru': 'ru',
    'en': 'en',
}
DEFAULT_LANGUAGE = 'uz-lat'


def localized(obj, base, lang):
    """Return obj.<base>_<lang>. If that field is empty, fall back to uz-lat (always filled)."""
    suffix = LANGUAGE_SUFFIX.get(lang, LANGUAGE_SUFFIX[DEFAULT_LANGUAGE])
    value = getattr(obj, f'{base}_{suffix}', '') or ''
    return value or getattr(obj, f'{base}_uz_lat', '')


def absolute_url(request, file_field):
    """Full URL of an uploaded file, or None when there is no file."""
    if not file_field:
        return None
    return request.build_absolute_uri(file_field.url)


class LanguageMixin:
    """Adds a `lang` value to the serializer context (from ?lang=...)."""

    @property
    def lang(self):
        request = self.context.get('request')
        return request.query_params.get('lang', DEFAULT_LANGUAGE) if request else DEFAULT_LANGUAGE


def videos_of(obj, context, lang):
    """Published videos of a mall, shop or item."""
    result = []
    for video in obj.videos.filter(is_published=True):
        result.append({
            'id': video.pk,
            'title': localized(video, 'title', lang),
            'file': absolute_url(context['request'], video.file),
            'url': video.url or None,
        })
    return result


def rating_of(obj):
    """Average stars and number of visible commentaries."""
    data = obj.commentaries.filter(is_hidden=False).aggregate(average=Avg('rating'), count=Count('pk'))
    average = data['average']
    return {'average': None if average is None else round(float(average), 1), 'count': data['count']}


class FeedbackMixin(LanguageMixin, serializers.Serializer):
    """`videos` and `rating` of a detail answer."""

    videos = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()

    def get_videos(self, obj):
        return videos_of(obj, self.context, self.lang)

    def get_rating(self, obj):
        return rating_of(obj)


class CategorySerializer(LanguageMixin, serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'slug', 'name']

    def get_name(self, obj):
        return localized(obj, 'name', self.lang)


class MallSerializer(FeedbackMixin, serializers.ModelSerializer):
    photos = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    address = serializers.SerializerMethodField()

    class Meta:
        model = Mall
        fields = [
            'name', 'address', 'phone', 'opens_at', 'closes_at',
            'latitude', 'longitude', 'website', 'instagram', 'photos', 'videos', 'rating',
        ]

    def get_name(self, obj):
        return localized(obj, 'name', self.lang)

    def get_photos(self, obj):
        return [absolute_url(self.context['request'], p.image) for p in obj.photos.all()]

    def get_address(self, obj):
        return localized(obj, 'address', self.lang)


class InstagramPostSerializer(LanguageMixin, serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    cover = serializers.SerializerMethodField()
    shop = serializers.SerializerMethodField()

    class Meta:
        model = InstagramPost
        fields = ['id', 'url', 'kind', 'title', 'cover', 'shop']

    def get_title(self, obj):
        return localized(obj, 'title', self.lang)

    def get_cover(self, obj):
        return absolute_url(self.context['request'], obj.cover)

    def get_shop(self, obj):
        if not obj.shop_id:
            return None  # the mall's own post
        return {'id': obj.shop_id, 'slug': obj.shop.slug, 'name': localized(obj.shop, 'name', self.lang)}


class FloorPhotoSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = FloorPhoto
        fields = ['id', 'image']

    def get_image(self, obj):
        return absolute_url(self.context['request'], obj.image)


class FloorSerializer(LanguageMixin, serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    map_svg = serializers.SerializerMethodField()
    photos = FloorPhotoSerializer(many=True, read_only=True)
    spaces = serializers.SerializerMethodField()

    class Meta:
        model = Floor
        fields = ['id', 'number', 'name', 'description', 'map_svg', 'photos', 'spaces']

    def get_spaces(self, obj):
        # The view prefetches only the empty ones.
        return [
            {'zone_id': s.zone_id, 'status': s.status, 'area_m2': s.area_m2, 'phone': s.phone or obj.mall.phone}
            for s in obj.spaces.all()
        ]

    def get_name(self, obj):
        return localized(obj, 'name', self.lang)

    def get_description(self, obj):
        return localized(obj, 'description', self.lang)

    def get_map_svg(self, obj):
        return absolute_url(self.context['request'], obj.map_svg)


class ShopListSerializer(LanguageMixin, serializers.ModelSerializer):
    """A shop card in a list: enough to show and to link to the detail page."""

    name = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)
    floor = serializers.SerializerMethodField()
    photo = serializers.SerializerMethodField()

    class Meta:
        model = Shop
        fields = [
            'id', 'slug', 'name', 'category', 'floor', 'photo',
            'phone', 'telegram', 'instagram', 'website', 'opens_at', 'closes_at', 'zone_id', 'is_featured',
        ]

    def get_name(self, obj):
        return localized(obj, 'name', self.lang)

    def get_floor(self, obj):
        return {'id': obj.floor_id, 'number': obj.floor.number, 'name': localized(obj.floor, 'name', self.lang)}

    def get_photo(self, obj):
        first = obj.photos.all()[:1]  # uses the prefetched list when available
        return absolute_url(self.context['request'], first[0].image) if first else None


class ItemSerializer(LanguageMixin, serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = ['id', 'kind', 'name', 'price_type', 'price', 'is_available', 'sellable_quantity', 'image']

    def get_image(self, obj):
        return absolute_url(self.context['request'], obj.image)

    def get_name(self, obj):
        return localized(obj, 'name', self.lang)


class PromotionSerializer(LanguageMixin, serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    banner = serializers.SerializerMethodField()
    shop = serializers.SerializerMethodField()

    class Meta:
        model = Promotion
        fields = ['id', 'title', 'discount_percent', 'banner', 'starts_at', 'ends_at', 'shop']

    def get_title(self, obj):
        return localized(obj, 'title', self.lang)

    def get_banner(self, obj):
        return absolute_url(self.context['request'], obj.banner)

    def get_shop(self, obj):
        return {'id': obj.shop_id, 'slug': obj.shop.slug, 'name': localized(obj.shop, 'name', self.lang)}


class ShopDetailSerializer(FeedbackMixin, ShopListSerializer):
    """The full shop page: texts, all photos, products, running promotions, Instagram posts."""

    description = serializers.SerializerMethodField()
    photos = serializers.SerializerMethodField()
    items = serializers.SerializerMethodField()
    promotions = serializers.SerializerMethodField()
    instagram_posts = InstagramPostSerializer(many=True, read_only=True)

    class Meta(ShopListSerializer.Meta):
        fields = ShopListSerializer.Meta.fields + [
            'description', 'photos', 'items', 'promotions', 'instagram_posts', 'videos', 'rating',
        ]

    def get_description(self, obj):
        return localized(obj, 'description', self.lang)

    def get_photos(self, obj):
        return [absolute_url(self.context['request'], p.image) for p in obj.photos.all()]

    def get_items(self, obj):
        return ItemSerializer(obj.items.all(), many=True, context=self.context).data

    def get_promotions(self, obj):
        active = Promotion.objects.active().filter(shop=obj)
        return PromotionSerializer(active, many=True, context=self.context).data


class ItemDetailSerializer(FeedbackMixin, ItemSerializer):
    """One product or service."""

    shop = serializers.SerializerMethodField()

    class Meta(ItemSerializer.Meta):
        fields = ItemSerializer.Meta.fields + ['shop', 'videos', 'rating']

    def get_shop(self, obj):
        return {'id': obj.shop_id, 'slug': obj.shop.slug, 'name': localized(obj.shop, 'name', self.lang)}


class NewsSerializer(LanguageMixin, serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    text = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = News
        fields = ['id', 'title', 'text', 'image', 'published_at']

    def get_title(self, obj):
        return localized(obj, 'title', self.lang)

    def get_text(self, obj):
        return localized(obj, 'text', self.lang)

    def get_image(self, obj):
        return absolute_url(self.context['request'], obj.image)
