"""OpenAPI descriptions of every endpoint (Uzbek). Imported by core/urls.py.

Rule (AGENTS.md §6): a new or changed endpoint is described here in the same commit.
core/tests/test_api_schema.py fails when this is forgotten.
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_field, extend_schema_view
from rest_framework import serializers

from . import auth_views, catalog_views, comment_views, order_views, views
from . import serializers as catalog
from .models import Item, Order, Space, User


# ---------- Shapes of the answers that views build by hand ----------

class HealthSerializer(serializers.Serializer):
    status = serializers.CharField(help_text='ok yoki error')
    version = serializers.CharField()
    database = serializers.CharField(help_text='ok yoki error')


class DetailSerializer(serializers.Serializer):
    detail = serializers.CharField()


class TelegramResetDoneSerializer(DetailSerializer):
    email_unverified = serializers.BooleanField(help_text='Email saqlandi, lekin qayta tasdiqlash kerak')


class UserSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField(allow_blank=True, help_text='Fikr yonida ko‘rinadigan ism')
    phone = serializers.CharField(allow_null=True)
    email = serializers.CharField(allow_blank=True)
    role = serializers.ChoiceField(choices=User.Role.choices)
    phone_verified = serializers.BooleanField()
    email_verified = serializers.BooleanField()
    telegram_linked = serializers.BooleanField()
    can_buy = serializers.BooleanField(help_text='Savat va buyurtma ochiqmi')


class LoginAnswerSerializer(UserSerializer):
    access = serializers.CharField(help_text='Authorization: Bearer <access>')


class AccessSerializer(serializers.Serializer):
    access = serializers.CharField()


class LoginRequestSerializer(serializers.Serializer):
    phone = serializers.CharField(help_text='+998901234567')
    password = serializers.CharField()


class TelegramLinkSerializer(serializers.Serializer):
    url = serializers.URLField()
    expires_at = serializers.DateTimeField()


class UidTokenSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(UidTokenSerializer):
    password = serializers.CharField(min_length=8)


class TelegramResetSerializer(serializers.Serializer):
    phone = serializers.CharField()


class TelegramResetConfirmSerializer(TelegramResetSerializer):
    code = serializers.CharField(help_text='6 xonali kod')
    password = serializers.CharField(min_length=8)


class CodeChannelSerializer(serializers.Serializer):
    channel = serializers.ChoiceField(choices=['telegram', 'email'])


class NamedShopSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    slug = serializers.SlugField()
    name = serializers.CharField()


class FloorRefSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    number = serializers.IntegerField()
    name = serializers.CharField()


class SpaceRefSerializer(serializers.Serializer):
    zone_id = serializers.CharField()
    status = serializers.ChoiceField(choices=Space.Status.choices)
    area_m2 = serializers.IntegerField(allow_null=True)
    phone = serializers.CharField(allow_blank=True)


class CartLineSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    item_id = serializers.UUIDField()
    name = serializers.CharField()
    image = serializers.URLField(allow_null=True)
    kind = serializers.ChoiceField(choices=Item.Kind.choices)
    price_type = serializers.ChoiceField(choices=Item.PriceType.choices)
    unit_price = serializers.IntegerField(allow_null=True)
    quantity = serializers.IntegerField()
    line_total = serializers.IntegerField(allow_null=True)
    problem = serializers.CharField(allow_null=True, help_text='Nega sotib olib bo‘lmasligi yoki null')


class CartShopSerializer(serializers.Serializer):
    shop = NamedShopSerializer()
    lines = CartLineSerializer(many=True)
    subtotal = serializers.IntegerField()
    has_unpriced = serializers.BooleanField()


class CartSerializer(serializers.Serializer):
    shops = CartShopSerializer(many=True)
    total = serializers.IntegerField()
    has_unpriced = serializers.BooleanField()


class QuantitySerializer(serializers.Serializer):
    quantity = serializers.IntegerField(max_value=999, help_text='0 bo‘lsa qator o‘chadi')


class OrderShopSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    slug = serializers.SlugField(allow_null=True, help_text='Do‘kon saytda ko‘rinmasa null')
    floor = FloorRefSerializer(allow_null=True)
    zone_id = serializers.CharField(allow_null=True, allow_blank=True)


class OrderLineSerializer(serializers.Serializer):
    item_id = serializers.UUIDField(allow_null=True, help_text='Mahsulot o‘chirilgan bo‘lsa null')
    name = serializers.CharField()
    image = serializers.URLField(allow_null=True, help_text='Mahsulotning hozirgi rasmi')
    quantity = serializers.IntegerField()
    unit_price = serializers.IntegerField(allow_null=True)
    price_type = serializers.ChoiceField(choices=Item.PriceType.choices)


class OrderSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    number = serializers.CharField()
    shop = OrderShopSerializer()
    status = serializers.ChoiceField(choices=Order.Status.choices)
    total = serializers.IntegerField()
    has_unpriced_items = serializers.BooleanField()
    created_at = serializers.DateTimeField()
    lines = OrderLineSerializer(many=True)


class VideoSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    title = serializers.CharField(allow_blank=True)
    file = serializers.URLField(allow_null=True, help_text='Yuklangan MP4 manzili yoki null')
    url = serializers.URLField(allow_null=True, help_text='YouTube / Instagram havolasi yoki null')


class RatingSerializer(serializers.Serializer):
    average = serializers.FloatField(allow_null=True, help_text='1–5, yulduz qo‘yilmagan bo‘lsa null')
    count = serializers.IntegerField(help_text='Ko‘rinadigan fikrlar soni')


class NameRequestSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50, allow_blank=True)


# ---------- Types of the computed fields in the catalog serializers ----------

_URL = {'type': 'string', 'format': 'uri', 'nullable': True}
for _serializer, _fields in {
    catalog.CategorySerializer: ['name'],
    catalog.MallSerializer: ['name', 'address'],
    catalog.FloorSerializer: ['name', 'description'],
    catalog.ShopListSerializer: ['name'],
    catalog.ShopDetailSerializer: ['description'],
    catalog.ItemSerializer: ['name'],
    catalog.PromotionSerializer: ['title'],
    catalog.NewsSerializer: ['title', 'text'],
    catalog.InstagramPostSerializer: ['title'],
}.items():
    for _field in _fields:
        extend_schema_field(str)(getattr(_serializer, f'get_{_field}'))
for _method in (catalog.FloorPhotoSerializer.get_image, catalog.FloorSerializer.get_map_svg,
                catalog.ShopListSerializer.get_photo, catalog.PromotionSerializer.get_banner,
                catalog.NewsSerializer.get_image, catalog.InstagramPostSerializer.get_cover,
                catalog.ItemSerializer.get_image):
    extend_schema_field(_URL)(_method)
extend_schema_field(FloorRefSerializer)(catalog.ShopListSerializer.get_floor)
extend_schema_field(SpaceRefSerializer(many=True))(catalog.FloorSerializer.get_spaces)
extend_schema_field(NamedShopSerializer)(catalog.PromotionSerializer.get_shop)
extend_schema_field(NamedShopSerializer(allow_null=True))(catalog.InstagramPostSerializer.get_shop)
extend_schema_field(NamedShopSerializer)(catalog.ItemDetailSerializer.get_shop)
extend_schema_field(VideoSerializer(many=True))(catalog.FeedbackMixin.get_videos)
extend_schema_field(RatingSerializer)(catalog.FeedbackMixin.get_rating)
extend_schema_field({'type': 'array', 'items': {'type': 'string', 'format': 'uri'}})(catalog.ShopDetailSerializer.get_photos)
extend_schema_field({'type': 'array', 'items': {'type': 'string', 'format': 'uri'}})(catalog.MallSerializer.get_photos)
extend_schema_field(catalog.ItemSerializer(many=True))(catalog.ShopDetailSerializer.get_items)
extend_schema_field(catalog.PromotionSerializer(many=True))(catalog.ShopDetailSerializer.get_promotions)


# ---------- Endpoints ----------

def query(name, description, type=OpenApiTypes.STR, **kwargs):
    return OpenApiParameter(name, type, OpenApiParameter.QUERY, description=description, **kwargs)


LANG = query('lang', 'Matn tili', enum=list(catalog.LANGUAGE_SUFFIX), default=catalog.DEFAULT_LANGUAGE)

ERRORS = {
    400: 'Ma’lumot noto‘g‘ri',
    401: 'Token yo‘q yoki yaroqsiz',
    403: 'Ruxsat yo‘q',
    404: 'Topilmadi',
    429: 'So‘rovlar juda ko‘p',
}


def doc(view, method, tag, summary, description, answer, *, code=200, request=None, errors=(), parameters=()):
    responses = {code: answer}
    for error in errors:
        responses[error] = OpenApiResponse(OpenApiTypes.OBJECT, description=ERRORS[error])
    extend_schema_view(**{method: extend_schema(
        tags=[tag], summary=summary, description=description, request=request,
        responses=responses, parameters=list(parameters),
    )})(view)


BUYER = 'Faqat tasdiqlangan xaridor (Telegram bot yoki email). '
AUTH_LIMIT = ' Cheklov: 10 so‘rov/daqiqa.'

doc(views.health.cls, 'get', 'Tizim', 'Holat tekshiruvi', 'Server va baza ishlayotganini bildiradi.', HealthSerializer,
    errors=[429])
extend_schema_view(get=extend_schema(responses={200: HealthSerializer, 503: HealthSerializer}))(views.health.cls)

doc(catalog_views.MallView, 'get', 'Katalog', 'Savdo markazi', 'Nomi, manzili va ish vaqti.', catalog.MallSerializer,
    errors=[404], parameters=[LANG])
doc(catalog_views.CategoryListView, 'get', 'Katalog', 'Kategoriyalar', 'Do‘konlarni filtrlash uchun.',
    catalog.CategorySerializer(many=True), parameters=[LANG])
doc(catalog_views.FloorListView, 'get', 'Katalog', 'Qavatlar', 'Faqat nashr qilingan qavatlar. `spaces` — qavatdagi bo‘sh do‘kon joylari.',
    catalog.FloorSerializer(many=True), parameters=[LANG])
doc(catalog_views.ShopListView, 'get', 'Katalog', 'Do‘konlar va qidiruv', 'Sahifada 20 tadan.', catalog.ShopListSerializer,
    errors=[400, 404], parameters=[
        LANG,
        query('q', 'Do‘kon yoki mahsulot nomi'),
        query('lang_only', 'Faqat tanlangan tilda qidirish', OpenApiTypes.BOOL),
        query('category', 'Kategoriya slug’i'),
        query('floor', 'Qavat raqami', OpenApiTypes.INT),
        query('featured', 'true: faqat tanlangan do‘konlar', OpenApiTypes.BOOL),
        query('page_size', 'Sahifadagi do‘konlar soni: sukut 20, ko‘pi bilan 100', OpenApiTypes.INT),
    ])
doc(catalog_views.ShopDetailView, 'get', 'Katalog', 'Do‘kon sahifasi', 'Mahsulotlar, aksiyalar va postlar bilan.',
    catalog.ShopDetailSerializer, errors=[404], parameters=[LANG])
doc(catalog_views.PromotionListView, 'get', 'Katalog', 'Aksiyalar', 'Faqat hozir amal qilayotganlari, yangisi birinchi.',
    catalog.PromotionSerializer, parameters=[LANG])
doc(catalog_views.InstagramPostListView, 'get', 'Katalog', 'Instagram postlari',
    'Sukut bo‘yicha markazning o‘z postlari. `scope=all`: markaz va do‘konlar birga, ko‘pi bilan 12 ta.',
    catalog.InstagramPostSerializer(many=True), parameters=[
        LANG,
        query('scope', '`all`: do‘kon postlari ham', enum=['all']),
        query('kind', 'Faqat videolar', enum=['video']),
    ])

doc(auth_views.RegisterView, 'post', 'Hisob', 'Ro‘yxatdan o‘tish',
    'Xaridor hisobi yaratadi. Refresh token httpOnly cookie’da keladi.' + AUTH_LIMIT,
    LoginAnswerSerializer, code=201, request=auth_views.RegisterSerializer, errors=[400, 429])
doc(auth_views.LoginView, 'post', 'Hisob', 'Kirish', 'Xato sababi ochiq aytilmaydi.' + AUTH_LIMIT,
    LoginAnswerSerializer, request=LoginRequestSerializer, errors=[400, 429])
doc(auth_views.RefreshView, 'post', 'Hisob', 'Tokenni yangilash',
    'refresh_token cookie kerak. Cookie har safar almashadi.', AccessSerializer, errors=[401, 403],
    parameters=[OpenApiParameter('X-Requested-With', str, OpenApiParameter.HEADER, required=True,
                                 description='Ixtiyoriy qiymat; boshqa saytdan soxta so‘rovni to‘sadi')])
doc(auth_views.LogoutView, 'post', 'Hisob', 'Chiqish', 'Refresh token bekor qilinadi.', DetailSerializer, errors=[429])
doc(auth_views.MeView, 'get', 'Hisob', 'Mening profilim', 'Kim kirgani va nima tasdiqlangani.', UserSerializer,
    errors=[401])

doc(auth_views.TelegramLinkView, 'post', 'Tasdiqlash', 'Telegram havolasi', 'Bir martalik bot havolasi, 15 daqiqa.' + AUTH_LIMIT,
    TelegramLinkSerializer, errors=[401, 429])
extend_schema_view(post=extend_schema(responses={
    200: TelegramLinkSerializer, 401: OpenApiResponse(OpenApiTypes.OBJECT, description=ERRORS[401]),
    429: OpenApiResponse(OpenApiTypes.OBJECT, description=ERRORS[429]),
    503: OpenApiResponse(DetailSerializer, description='Bot sozlanmagan'),
}))(auth_views.TelegramLinkView)
doc(auth_views.TelegramVerifyView, 'post', 'Tasdiqlash', 'Telefonni kod bilan tasdiqlash',
    'Botga kontakt yuborilgach kelgan 6 xonali kod. 5 daqiqa, 5 urinish.' + AUTH_LIMIT,
    UserSerializer, request=auth_views.CodeSerializer, errors=[400, 401, 429])
doc(auth_views.TelegramPasswordResetRequestView, 'post', 'Tasdiqlash', 'Parolni Telegram orqali tiklash so‘rovi',
    'Javob har doim bir xil.' + AUTH_LIMIT, DetailSerializer, request=TelegramResetSerializer, errors=[429])
doc(auth_views.TelegramPasswordResetConfirmView, 'post', 'Tasdiqlash', 'Telegram kodi bilan yangi parol',
    'Telefon, kod va yangi parol. Kod saytdan so‘ralgan yoki botdan (`t.me/<bot>?start=reset`) olingan bo‘lishi mumkin.' + AUTH_LIMIT, TelegramResetDoneSerializer, request=TelegramResetConfirmSerializer,
    errors=[400, 429])
doc(auth_views.EmailVerificationRequestView, 'post', 'Tasdiqlash', 'Email xatini yuborish',
    'Hisobdagi emailga havola yuboradi.' + AUTH_LIMIT, DetailSerializer, errors=[400, 401, 429])
doc(auth_views.EmailVerificationConfirmView, 'post', 'Tasdiqlash', 'Emailni tasdiqlash',
    'Xatdagi uid va token.' + AUTH_LIMIT, UserSerializer, request=UidTokenSerializer, errors=[400, 429])
doc(auth_views.PasswordResetRequestView, 'post', 'Tasdiqlash', 'Parolni tiklash so‘rovi',
    'Javob har doim bir xil: email bor-yo‘qligi oshkor bo‘lmaydi.' + AUTH_LIMIT,
    DetailSerializer, request=PasswordResetRequestSerializer, errors=[429])
doc(auth_views.PasswordResetConfirmView, 'post', 'Tasdiqlash', 'Yangi parol o‘rnatish',
    'Xatdagi uid va token bilan.' + AUTH_LIMIT, DetailSerializer, request=PasswordResetConfirmSerializer, errors=[400, 429])

doc(order_views.CartView, 'get', 'Savat', 'Savatni ko‘rish', BUYER + 'Do‘konlar bo‘yicha guruhlangan.',
    CartSerializer, errors=[401, 403], parameters=[LANG])
doc(order_views.CartItemsView, 'post', 'Savat', 'Savatga qo‘shish', BUYER + 'Mavjud qatorning miqdori almashtiriladi.',
    CartSerializer, code=201, request=order_views.AddToCartSerializer, errors=[400, 401, 403, 404], parameters=[LANG])
doc(order_views.CartItemDetailView, 'patch', 'Savat', 'Miqdorni o‘zgartirish', BUYER + '{item_id} — mahsulot ID si.',
    CartSerializer, request=QuantitySerializer, errors=[400, 401, 403, 404], parameters=[LANG])
doc(order_views.CartItemDetailView, 'delete', 'Savat', 'Savatdan o‘chirish', BUYER + '{item_id} — mahsulot ID si.',
    CartSerializer, errors=[401, 403, 404], parameters=[LANG])

doc(order_views.CheckoutCodeView, 'post', 'Buyurtma', 'Buyurtma kodini yuborish',
    BUYER + 'Kod Telegram’ga, u bog‘lanmagan bo‘lsa emailga boradi. Qayta so‘rash: 60 soniyadan keyin.' + AUTH_LIMIT,
    CodeChannelSerializer, errors=[400, 401, 403, 429])
doc(order_views.CheckoutView, 'post', 'Buyurtma', 'Buyurtma berish',
    BUYER + 'Har do‘konga alohida buyurtma; bitta qator yaroqsiz bo‘lsa hech biri yaratilmaydi. To‘lov yo‘q.',
    OrderSerializer(many=True), code=201, request=auth_views.CodeSerializer, errors=[400, 401, 403], parameters=[LANG])
doc(order_views.OrderListView, 'get', 'Buyurtma', 'Buyurtmalarim', BUYER + 'Faqat o‘ziniki.', OrderSerializer(many=True),
    errors=[401, 403], parameters=[LANG])
doc(order_views.OrderDetailView, 'get', 'Buyurtma', 'Bitta buyurtma', BUYER + 'Birovniki 404.', OrderSerializer,
    errors=[401, 403, 404], parameters=[LANG])

doc(auth_views.MeView, 'patch', 'Hisob', 'Ismni o‘zgartirish', 'Fikr yonida ko‘rinadigan ism. Bo‘sh bo‘lsa «Xaridor».',
    UserSerializer, request=NameRequestSerializer, errors=[400, 401])

doc(comment_views.ItemDetailView, 'get', 'Katalog', 'Bitta mahsulot', 'Do‘koni, videolari va reytingi bilan.',
    catalog.ItemDetailSerializer, errors=[404], parameters=[LANG])

WRITE = ' Yozish: tasdiqlangan foydalanuvchi, 5 so‘rov/daqiqa.'
STARS = ' Yulduz (rating) ixtiyoriy, 1–5; do‘kon va mahsulotga faqat buyurtmasi yakunlangan xaridor, bir marta.'
for _view, _name, _rule in (
    (comment_views.MallCommentaryView, 'Savdo markazi', ' Yulduz ixtiyoriy, 1–5, bir marta.'),
    (comment_views.ShopCommentaryView, 'Do‘kon', STARS),
    (comment_views.ItemCommentaryView, 'Mahsulot', STARS),
):
    doc(_view, 'get', 'Fikrlar', f'{_name} haqidagi fikrlar', 'Yangisi birinchi, sahifada 20 tadan.',
        comment_views.CommentarySerializer(many=True), errors=[404], parameters=[LANG])
    doc(_view, 'post', 'Fikrlar', f'{_name} haqida fikr yozish', 'Matn 1000 belgigacha.' + _rule + WRITE,
        comment_views.CommentarySerializer, code=201, request=comment_views.CommentaryWriteSerializer,
        errors=[400, 401, 403, 404, 429], parameters=[LANG])
doc(comment_views.CommentaryDetailView, 'patch', 'Fikrlar', 'O‘z fikrini o‘zgartirish',
    'Matn o‘zgarsa do‘kon javobi o‘chadi. Yashirilgan fikr o‘zgartirilmaydi.' + WRITE,
    comment_views.CommentarySerializer, request=comment_views.CommentaryWriteSerializer,
    errors=[400, 401, 403, 404, 429], parameters=[LANG])
extend_schema_view(delete=extend_schema(
    tags=['Fikrlar'], summary='O‘z fikrini o‘chirish', description='Yashirilgan fikr o‘chirilmaydi.' + WRITE,
    request=None, responses={204: OpenApiResponse(description='O‘chirildi'), **{
        code: OpenApiResponse(OpenApiTypes.OBJECT, description=ERRORS[code]) for code in (401, 403, 404, 429)}},
))(comment_views.CommentaryDetailView)

doc(catalog_views.NewsListView, 'get', 'Katalog', 'Savdo markazi yangiliklari', 'Yangisi birinchi, sahifada 20 tadan.',
    catalog.NewsSerializer, errors=[404], parameters=[LANG])
