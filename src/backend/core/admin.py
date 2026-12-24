from django import forms
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.exceptions import ValidationError
from django.db.models import Q

from .models import (
    Category,
    Commentary,
    Floor,
    FloorPhoto,
    InstagramPost,
    Item,
    Mall,
    Notification,
    Order,
    OrderItem,
    Promotion,
    Shop,
    ShopPhoto,
    SupportMessage,
    User,
    Video,
)


class MallAdminSite(AdminSite):
    """Full admin for the mall staff, served at /admin/."""

    site_header = 'Mall administration'
    site_title = 'Mall admin'
    index_title = 'Dashboard'

    def has_permission(self, request):
        # Only admins. A tenant who logs in here is sent back to the login page.
        user = request.user
        return user.is_authenticated and user.is_active and user.role == User.Role.ADMIN


class TenantAdminSite(AdminSite):
    """Separate admin for shop tenants, served at /tenant/.

    A model that is not registered on this site cannot be reached from it.
    """

    site_header = 'Tenant console'
    site_title = 'Tenant console'
    index_title = 'My shops'

    def has_permission(self, request):
        user = request.user
        return user.is_authenticated and user.is_active and user.role in (
            User.Role.TENANT,
            User.Role.ADMIN,
        )


mall_admin_site = MallAdminSite(name='mall_admin')
tenant_admin_site = TenantAdminSite(name='tenant_admin')


# ---------- Shared pieces ----------

LANGUAGE_SEARCH = ['name_uz_lat', 'name_uz_cyr', 'name_ru', 'name_en']


class TenantScopeMixin:
    """For tenants: only rows that belong to their own shops are shown and allowed.

    shop_path is the lookup from this model to Shop ("shop" for Item, Promotion...).
    Admins (role admin) see everything.
    """

    shop_path = 'shop'

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.role == User.Role.TENANT:
            qs = qs.filter(**{f'{self.shop_path}__tenants': request.user}).distinct()
        return qs

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'shop' and request.user.role == User.Role.TENANT:
            kwargs['queryset'] = Shop.objects.filter(tenants=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == 'items' and request.user.role == User.Role.TENANT:
            kwargs['queryset'] = Item.objects.filter(shop__tenants=request.user).distinct()
        return super().formfield_for_manytomany(db_field, request, **kwargs)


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
    fieldsets = BaseUserAdmin.fieldsets + (
        # telegram_id: for tenants and admins, send /id to the bot and put the number here.
        ('Mall', {'fields': ('role', 'phone', 'telegram_id')}),
    )
    # is_staff is calculated from role in User.save(), so it is shown but not edited.
    readonly_fields = ('is_staff',)
    list_display = ('username', 'role', 'phone', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'phone', 'email')


@admin.register(Mall, site=mall_admin_site)
class MallAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'phone', 'opens_at', 'closes_at')
    search_fields = LANGUAGE_SEARCH
    inlines = [VideoInline]


@admin.register(Floor, site=mall_admin_site)
class FloorAdmin(admin.ModelAdmin):
    list_display = ('number', 'name_uz_lat', 'mall', 'order', 'is_published')
    list_filter = ('mall', 'is_published')
    search_fields = LANGUAGE_SEARCH
    inlines = [FloorPhotoInline]


@admin.register(Category, site=mall_admin_site)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'slug', 'order')
    search_fields = LANGUAGE_SEARCH
    prepopulated_fields = {'slug': ('name_en',)}


@admin.register(Shop, site=mall_admin_site)
class ShopAdmin(admin.ModelAdmin):
    list_display = ('name_uz_lat', 'floor', 'category', 'status', 'is_active')
    list_filter = ('floor', 'category', 'status', 'is_active')
    search_fields = LANGUAGE_SEARCH + ['phone', 'telegram']
    filter_horizontal = ('tenants',)
    inlines = [ShopPhotoInline, InstagramPostInline, VideoInline]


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
    list_display = ('title_uz_lat', 'shop', 'status', 'starts_at', 'ends_at', 'is_pinned', 'channel_sent_at')
    list_filter = ('status', 'is_pinned', 'shop')
    search_fields = ['title_uz_lat', 'title_ru', 'title_uz_cyr', 'title_en']
    filter_horizontal = ('items',)
    readonly_fields = ('channel_status', 'channel_sent_at')  # changed only by the bot approval


@admin.register(InstagramPost, site=mall_admin_site)
class InstagramPostAdmin(admin.ModelAdmin):
    list_display = ('url', 'kind', 'mall', 'shop', 'is_published')
    list_filter = ('kind', 'is_published')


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
    fields = ('author_name', 'mall', 'shop', 'item', 'text', 'rating', 'reply', 'replied_at', 'is_hidden', 'created_at')

    @admin.display(description='Author')
    def author_name(self, obj):
        return obj.author.first_name or 'Customer'

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Commentary, site=mall_admin_site)
class CommentaryAdmin(CommentaryAdminBase):
    # A mall admin hides (and shows) a commentary and may answer it.
    readonly_fields = ('author_name', 'mall', 'shop', 'item', 'text', 'rating', 'replied_at', 'created_at')


# ---------- Tenant console (/tenant/): only their own shops ----------

@admin.register(Shop, site=tenant_admin_site)
class ShopTenantAdmin(TenantScopeMixin, admin.ModelAdmin):
    """A tenant edits their shop's contacts, texts, photos and Instagram links.

    Tenants cannot create shops, move them, change their category, or add other tenants.
    """

    shop_path = None  # the shop is the row itself
    list_display = ('name_uz_lat', 'floor', 'category', 'status')
    search_fields = LANGUAGE_SEARCH
    readonly_fields = ('slug', 'floor', 'zone_id', 'category', 'status', 'is_active', 'tenants', 'created_at')
    inlines = [ShopPhotoInline, InstagramPostInline, VideoInline]

    def get_queryset(self, request):
        qs = admin.ModelAdmin.get_queryset(self, request)
        if request.user.role == User.Role.TENANT:
            qs = qs.filter(tenants=request.user).distinct()
        return qs

    def has_add_permission(self, request):
        return request.user.role == User.Role.ADMIN

    def has_delete_permission(self, request, obj=None):
        return request.user.role == User.Role.ADMIN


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
        qs = super().get_queryset(request)
        if request.user.role == User.Role.TENANT:
            qs = qs.filter(Q(shop__tenants=request.user) | Q(item__shop__tenants=request.user)).distinct()
        return qs
