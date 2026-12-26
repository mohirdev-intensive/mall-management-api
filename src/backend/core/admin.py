from functools import partial

from django import forms
from django.conf import settings
from django.contrib import admin, messages
from django.contrib.admin import AdminSite
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import path, reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django_otp.plugins.otp_totp.models import TOTPDevice

from .admin_2fa import leave_two_factor, two_factor

from .admin_telegram import link_telegram
from .models import (
    Category,
    Commentary,
    Floor,
    FloorPhoto,
    InstagramPost,
    Item,
    Mall,
    MallPhoto,
    News,
    Notification,
    Order,
    OrderItem,
    Promotion,
    Shop,
    ShopPhoto,
    Space,
    SupportMessage,
    User,
    Video,
)
from .svg_validation import element_ids


class TelegramLinkSite(AdminSite):
    """Adds the page where the logged-in person links their own Telegram."""

    index_template = 'core/admin_index.html'

    role = None  # who may use the site

    def role_allows(self, user):
        return user.is_authenticated and user.is_active and user.role == self.role

    def has_permission(self, request):
        return self.role_allows(request.user) and (not settings.ADMIN_2FA or request.user.is_verified())

    def login(self, request, extra_context=None):
        # Password accepted, code not yet: go to the second step.
        if settings.ADMIN_2FA and self.role_allows(request.user) and not request.user.is_verified():
            target = request.GET.get('next', reverse(f'{self.name}:index'))
            return redirect(f"{reverse(f'{self.name}:two_factor')}?{urlencode({'next': target})}")
        return super().login(request, extra_context)

    def get_urls(self):
        page = self.admin_view(partial(link_telegram, self))
        # Not wrapped in admin_view: that needs the second factor, which this page gives.
        second_step = never_cache(csrf_protect(partial(two_factor, self)))
        return [
            path('2fa/', second_step, name='two_factor'),
            path('2fa/logout/', never_cache(csrf_protect(partial(leave_two_factor, self))), name='two_factor_logout'),
            path('telegram/', page, name='telegram'),
        ] + super().get_urls()


class MallAdminSite(TelegramLinkSite):
    """Full admin for the mall staff, served at /admin/."""

    site_header = 'Mall administration'
    site_title = 'Mall admin'
    index_title = 'Dashboard'
    role = User.Role.ADMIN  # a tenant who logs in here is sent back to the login page


class TenantAdminSite(TelegramLinkSite):
    """Separate admin for shop tenants, served at /tenant/.

    A model that is not registered on this site cannot be reached from it.
    """

    site_header = 'Tenant console'
    site_title = 'Tenant console'
    index_title = 'My shops'
    role = User.Role.TENANT


mall_admin_site = MallAdminSite(name='mall_admin')
tenant_admin_site = TenantAdminSite(name='tenant_admin')


# ---------- Shared pieces ----------

LANGUAGE_SEARCH = ['name_uz_lat', 'name_uz_cyr', 'name_ru', 'name_en']


class TenantScopeMixin:
    """Only rows that belong to their own shops are shown and allowed.

    shop_path is the lookup from this model to Shop ("shop" for Item, Promotion...).
    """

    shop_path = 'shop'

    def get_queryset(self, request):
        return super().get_queryset(request).filter(**{f'{self.shop_path}__tenants': request.user}).distinct()

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'shop':
            kwargs['queryset'] = Shop.objects.filter(tenants=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == 'items':
            kwargs['queryset'] = Item.objects.filter(shop__tenants=request.user).distinct()
        return super().formfield_for_manytomany(db_field, request, **kwargs)


class MallPhotoInline(admin.TabularInline):
    model = MallPhoto
    extra = 1


class FloorPhotoInline(admin.TabularInline):
    model = FloorPhoto
    extra = 1


class ShopPhotoInline(admin.TabularInline):
    model = ShopPhoto
    extra = 1


class InstagramPostInline(admin.TabularInline):
    model = InstagramPost
    fk_name = 'shop'
    extra = 0


class VideoInline(admin.StackedInline):
    """An MP4 file or a YouTube / Instagram link per row."""

    model = Video
    extra = 0
    fields = ('file', 'url', 'title_uz_lat', 'title_uz_cyr', 'title_ru', 'title_en', 'order', 'is_published')


# ---------- Mall admin site (/admin/): everything ----------

@admin.register(User, site=mall_admin_site)
class UserAdmin(BaseUserAdmin):
    """A mall admin opens and blocks tenant accounts (and edits their own). Customers, other
    admins, roles and permissions are for the superuser only."""

    fieldsets = BaseUserAdmin.fieldsets + (
        # telegram_id is for the superuser only: everyone else links their own (/…/telegram/).
        ('Mall', {'fields': ('role', 'phone', 'telegram_id')}),
    )
    mall_fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Contact', {'fields': ('first_name', 'last_name', 'email', 'phone', 'is_active')}),
    )
    # is_staff is calculated from role in User.save(), so it is shown but not edited.
    readonly_fields = ('is_staff',)
    list_display = ('username', 'role', 'phone', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'phone', 'email')

    def get_fieldsets(self, request, obj=None):
        if obj is not None and not request.user.is_superuser:
            return self.mall_fieldsets
        return super().get_fieldsets(request, obj)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(Q(role=User.Role.TENANT) | Q(pk=request.user.pk))

    def save_model(self, request, obj, form, change):
        if not change and not request.user.is_superuser:
            obj.role = User.Role.TENANT  # the only kind of account a mall admin creates
        super().save_model(request, obj, form, change)


@admin.register(Mall, site=mall_admin_site)
class MallAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'phone', 'opens_at', 'closes_at')
    search_fields = LANGUAGE_SEARCH
    inlines = [MallPhotoInline, VideoInline]


@admin.register(News, site=mall_admin_site)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title_uz_lat', 'published_at', 'is_published')
    list_filter = ('is_published',)
    search_fields = ['title_uz_lat', 'title_ru', 'text_uz_lat', 'text_ru']


@admin.register(Floor, site=mall_admin_site)
class FloorAdmin(admin.ModelAdmin):
    list_display = ('number', 'name_uz_lat', 'mall', 'order', 'is_published')
    list_filter = ('mall', 'is_published')
    search_fields = LANGUAGE_SEARCH
    inlines = [FloorPhotoInline]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if 'map_svg' in form.changed_data and obj.map_svg:
            self._warn_missing_zones(request, obj)

    def _warn_missing_zones(self, request, floor):
        """A warning, not an error: the map is saved and the zone ids are fixed afterwards."""
        with floor.map_svg.open('rb') as file:
            ids = element_ids(file)
        zones = set(floor.shops.exclude(zone_id='').values_list('zone_id', flat=True))
        zones |= set(floor.spaces.values_list('zone_id', flat=True))
        missing = sorted(zones - ids)
        if missing:
            self.message_user(request, f"These zone ids are not in the map: {', '.join(missing)}", messages.WARNING)


@admin.register(Space, site=mall_admin_site)
class SpaceAdmin(admin.ModelAdmin):
    """Empty places on the map: for rent, opening soon or under repair. Mall admin only."""

    list_display = ('zone_id', 'floor', 'status', 'area_m2', 'phone')
    list_filter = ('floor', 'status')
    search_fields = ('zone_id', 'phone')


@admin.register(Category, site=mall_admin_site)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'slug', 'order')
    search_fields = LANGUAGE_SEARCH
    prepopulated_fields = {'slug': ('name_en',)}


@admin.register(Shop, site=mall_admin_site)
class ShopAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'floor', 'category', 'status', 'is_active', 'is_featured')
    list_filter = ('floor', 'category', 'status', 'is_active', 'is_featured')
    search_fields = LANGUAGE_SEARCH + ['phone', 'telegram']
    filter_horizontal = ('tenants',)
    inlines = [ShopPhotoInline, InstagramPostInline, VideoInline]
    # What the mall decides: which shop, where, which category, who rents it, and whether the rent goes on.
    MALL_FIELDS = ('name_uz_lat', 'name_uz_cyr', 'name_ru', 'name_en', 'floor', 'zone_id', 'category',
                   'tenants', 'is_active', 'is_featured')

    def get_fields(self, request, obj=None):
        return super().get_fields(request, obj) if request.user.is_superuser else self.MALL_FIELDS

    def get_inlines(self, request, obj):
        return self.inlines if request.user.is_superuser else []

    def get_readonly_fields(self, request, obj=None):
        if obj is not None and not request.user.is_superuser:
            return ('name_uz_lat', 'name_uz_cyr', 'name_ru', 'name_en')  # the tenant's from now on
        return ()

    def get_form(self, request, obj=None, change=False, **kwargs):
        form = super().get_form(request, obj, change=change, **kwargs)
        if obj is not None or request.user.is_superuser:
            return form

        class NewDraftShopForm(form):
            # A draft before validation: the tenant writes the texts and publishes it.
            def __init__(self, *args, **options):
                super().__init__(*args, **options)
                self.instance.status = Shop.Status.DRAFT

        return NewDraftShopForm


@admin.register(Item, site=mall_admin_site)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'shop', 'kind', 'price_type', 'price', 'is_available')
    list_filter = ('shop', 'kind', 'is_available')
    search_fields = ['name_uz_lat', 'name_ru', 'name_uz_cyr', 'name_en']
    inlines = [VideoInline]


class PromotionAdminForm(forms.ModelForm):
    """Items in a promotion must belong to the promotion's own shop.

    A model's clean() cannot see the many-to-many items before they are saved,
    so the check lives in the form.
    """

    class Meta:
        model = Promotion
        fields = '__all__'

    def clean(self):
        cleaned = super().clean()
        shop = cleaned.get('shop')
        items = cleaned.get('items') or []
        if shop and any(item.shop_id != shop.pk for item in items):
            raise ValidationError({'items': "All items must belong to this promotion's shop."})
        return cleaned


@admin.register(Promotion, site=mall_admin_site)
class PromotionAdmin(admin.ModelAdmin):
    form = PromotionAdminForm
    list_display = ('title_uz_lat', 'shop', 'status', 'starts_at', 'ends_at', 'channel_sent_at')
    list_filter = ('status', 'shop')
    search_fields = ['title_uz_lat', 'title_ru', 'title_uz_cyr', 'title_en']
    filter_horizontal = ('items',)
    readonly_fields = ('channel_status', 'channel_sent_at')  # changed only by the bot approval


@admin.register(InstagramPost, site=mall_admin_site)
class InstagramPostAdmin(admin.ModelAdmin):
    list_display = ('url', 'kind', 'mall', 'shop', 'is_published')
    list_filter = ('kind', 'is_published')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(mall__isnull=False)

    def get_exclude(self, request, obj=None):
        return None if request.user.is_superuser else ('shop',)


@admin.register(Notification, site=mall_admin_site)
class NotificationAdmin(admin.ModelAdmin):
    # Failed messages: filter by status "Failed", the reason is in "last error".
    list_display = ('title', 'channel', 'status', 'attempts', 'last_error', 'user', 'created_at', 'sent_at')
    list_filter = ('status', 'channel')
    search_fields = ['title']
    readonly_fields = ('order', 'attempts', 'last_error', 'created_at', 'sent_at', 'chat_id', 'buttons', 'alerted_at')


@admin.register(SupportMessage, site=mall_admin_site)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ('ref', 'user', 'answered_by', 'text', 'created_at')
    search_fields = ('ref', 'text')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False  # history of a conversation

    def has_delete_permission(self, request, obj=None):
        return False


class CommentaryAdminBase(admin.ModelAdmin):
    """Nobody writes or deletes other people's words in an admin site."""

    list_display = ('__str__', 'shop', 'item', 'rating', 'is_hidden', 'created_at')
    list_filter = ('is_hidden', 'rating')
    search_fields = ['text', 'reply']
    fields = ('author_name', 'mall', 'shop', 'item', 'text', 'rating', 'reply', 'replied_at', 'complaint',
              'is_hidden', 'created_at')

    @admin.display(description='Author')
    def author_name(self, obj):
        return obj.author.first_name or 'Customer'

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Commentary, site=mall_admin_site)
class CommentaryAdmin(CommentaryAdminBase):
    """A mall admin sees what was said about the mall. The superuser sees all, with the complaints."""

    readonly_fields = ('author_name', 'mall', 'shop', 'item', 'text', 'rating', 'replied_at', 'complaint', 'created_at')
    list_display = ('__str__', 'shop', 'item', 'rating', 'complaint', 'is_hidden', 'created_at')
    list_filter = ('is_hidden', 'rating', ('complaint', admin.EmptyFieldListFilter))

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(mall__isnull=False)


# ---------- Tenant console (/tenant/): only their own shops ----------

@admin.register(Shop, site=tenant_admin_site)
class ShopTenantAdmin(TenantScopeMixin, admin.ModelAdmin):
    """A tenant edits their shop's contacts, texts, photos and Instagram links.

    Tenants cannot create shops, move them, change their category, or add other tenants.
    """

    shop_path = None  # the shop is the row itself
    list_display = ('name_uz_lat', 'floor', 'category', 'status')
    search_fields = LANGUAGE_SEARCH
    exclude = ('is_featured',)  # the mall's choice
    readonly_fields = ('slug', 'floor', 'zone_id', 'category', 'is_active', 'tenants', 'created_at')
    inlines = [ShopPhotoInline, InstagramPostInline, VideoInline]

    def get_queryset(self, request):
        return admin.ModelAdmin.get_queryset(self, request).filter(tenants=request.user).distinct()

    def has_add_permission(self, request):
        return False  # the mall opens shops

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Item, site=tenant_admin_site)
class ItemTenantAdmin(TenantScopeMixin, ItemAdmin):
    pass


@admin.register(Promotion, site=tenant_admin_site)
class PromotionTenantAdmin(TenantScopeMixin, PromotionAdmin):
    form = PromotionAdminForm
    readonly_fields = ('channel_status', 'channel_sent_at', 'created_at')


@admin.register(InstagramPost, site=tenant_admin_site)
class InstagramPostTenantAdmin(TenantScopeMixin, admin.ModelAdmin):
    exclude = ('mall',)  # the mall's own posts are managed by the mall admin only
    list_display = ('url', 'kind', 'shop', 'is_published')


# ---------- Orders: the mall sees all; a tenant sees orders of their shops and sets the status ----------

class OrderLineInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ('name_uz_lat', 'name_uz_cyr', 'name_ru', 'name_en', 'unit_price', 'price_type', 'quantity', 'item')


class OrderReadOnlyMixin:
    """Buyer, shop and amounts are a record of the purchase: nobody edits them after checkout."""

    readonly_fields = ('number', 'user', 'shop', 'buyer_phone', 'buyer_email', 'total', 'has_unpriced_items', 'created_at')
    inlines = [OrderLineInline]

    def has_add_permission(self, request):
        return False  # orders are made by checkout on the website, not in the admin

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Order, site=mall_admin_site)
class OrderAdmin(OrderReadOnlyMixin, admin.ModelAdmin):
    list_display = ('number', 'shop', 'user', 'status', 'total', 'has_unpriced_items', 'created_at')
    list_filter = ('status', 'shop', 'has_unpriced_items')
    search_fields = ('number', 'buyer_phone', 'buyer_email')


@admin.register(Order, site=tenant_admin_site)
class OrderTenantAdmin(TenantScopeMixin, OrderReadOnlyMixin, admin.ModelAdmin):
    list_display = ('number', 'shop', 'status', 'total', 'has_unpriced_items', 'created_at')
    list_filter = ('status',)
    # Tenants see the buyer's phone (needed to call them) but not the account itself.
    readonly_fields = ('number', 'shop', 'buyer_phone', 'buyer_email', 'total', 'has_unpriced_items', 'created_at')
    exclude = ('user',)



@admin.register(Commentary, site=tenant_admin_site)
class CommentaryTenantAdmin(CommentaryAdminBase):
    """A tenant reads what was said about their shops and items and answers. They cannot hide it."""

    readonly_fields = ('author_name', 'mall', 'shop', 'item', 'text', 'rating', 'replied_at', 'is_hidden', 'created_at')

    def get_queryset(self, request):
        own = Q(shop__tenants=request.user) | Q(item__shop__tenants=request.user)
        return super().get_queryset(request).filter(own).distinct()


# ---------- Second factor: the superuser can reset a lost phone ----------

@admin.register(TOTPDevice, site=mall_admin_site)
class TOTPDeviceAdmin(admin.ModelAdmin):
    """Only whose device and whether it is confirmed: the secret is never shown. Delete = reset."""

    list_display = ('user', 'confirmed')
    fields = readonly_fields = ('user', 'confirmed')

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
