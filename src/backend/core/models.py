import uuid

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.utils import timezone
from django.utils.text import slugify

from .media_validation import validate_cover_size, validate_image_size, validate_instagram_url, validate_video_file, validate_video_url
from .svg_validation import validate_svg


class UUIDModel(models.Model):
    """Base for every table: the primary key is a random UUID4, not a counter.

    Why: sequential IDs show how many orders or shops exist and can be guessed in URLs.
    (decisions 2026-12-22)
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class User(AbstractUser):
    """The one user table for customers, tenants and mall admins.

    Role decides what a person may do:
    - customer: registers themselves, shops and reads the catalog (no admin access)
    - tenant: logs in to the tenant console and manages their own shops
    - admin: logs in to the mall admin site and manages everything

    Tenant and admin roles are set only by an existing admin, in the Django admin.
    """

    class Role(models.TextChoices):
        CUSTOMER = 'customer', 'Customer'
        TENANT = 'tenant', 'Tenant'
        ADMIN = 'admin', 'Admin'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    # Null is allowed (admins may have no phone); PostgreSQL lets many rows have NULL.
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    # Verification (decisions 2026-12-22): phone is confirmed through the Telegram bot,
    # email through a link. Buying needs at least one of them (see is_verified_buyer).
    phone_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    telegram_id = models.BigIntegerField(unique=True, null=True, blank=True)

    @property
    def is_verified_buyer(self):
        """Only verified customers may add to cart and buy (decision 2026-12-22)."""
        return self.is_active and (self.phone_verified or self.email_verified)

    def save(self, *args, **kwargs):
        # Superusers are always admins, so createsuperuser cannot create a "customer" superuser.
        if self.is_superuser:
            self.role = self.Role.ADMIN
        # is_staff follows the role. Only tenants and admins may reach an admin site.
        self.is_staff = self.role in (self.Role.TENANT, self.Role.ADMIN)
        super().save(*args, **kwargs)

    def has_perm(self, perm, obj=None):
        # Each role gets only the model permissions listed for it. A superuser (the technical
        # account) may do everything. Row-level limits are applied in the admin classes.
        if self.is_active and self.role in ROLE_PERMISSIONS and not self.is_superuser:
            return perm in ROLE_PERMISSIONS[self.role]
        return super().has_perm(perm, obj)

    def has_module_perms(self, app_label):
        if self.is_active and self.role in ROLE_PERMISSIONS and app_label == 'core':
            return True
        return super().has_module_perms(app_label)


TENANT_PERMISSIONS = {
    'core.view_shop', 'core.change_shop',
    'core.view_shopphoto', 'core.add_shopphoto', 'core.change_shopphoto', 'core.delete_shopphoto',
    'core.view_item', 'core.add_item', 'core.change_item', 'core.delete_item',
    'core.view_promotion', 'core.add_promotion', 'core.change_promotion', 'core.delete_promotion',
    'core.view_instagrampost', 'core.add_instagrampost', 'core.change_instagrampost', 'core.delete_instagrampost',
    'core.view_order', 'core.change_order',
    'core.view_video', 'core.add_video', 'core.change_video', 'core.delete_video',
    'core.view_commentary', 'core.change_commentary',  # read, reply, complain; no hiding, no deleting
}


def _permissions(model, actions):
    return {f'core.{action}_{model}' for action in actions}


_ALL = ('view', 'add', 'change', 'delete')

# The mall admin works for the mall only (decisions 2026-12-25). Nothing about items, promotions
# or orders. "shop" is limited to opening a shop and renting it out; "user" to tenant accounts.
MALL_ADMIN_PERMISSIONS = set().union(
    *(_permissions(model, _ALL) for model in (
        'mall', 'mallphoto', 'news', 'floor', 'floorphoto', 'space', 'category', 'video', 'instagrampost')),
    _permissions('shop', ('view', 'add', 'change')),
    _permissions('user', ('view', 'add', 'change')),
    _permissions('commentary', ('view', 'change')),
    _permissions('supportmessage', ('view',)),
)

ROLE_PERMISSIONS = {User.Role.ADMIN: MALL_ADMIN_PERMISSIONS, User.Role.TENANT: TENANT_PERMISSIONS}


class Mall(UUIDModel):
    """The shopping center itself. The mall admin normally keeps one row."""

    name_uz_lat = models.CharField(max_length=200)
    name_uz_cyr = models.CharField(max_length=200)
    name_ru = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200)
    address_uz_lat = models.CharField(max_length=300)
    address_uz_cyr = models.CharField(max_length=300)
    address_ru = models.CharField(max_length=300)
    address_en = models.CharField(max_length=300)
    phone = models.CharField(max_length=20, blank=True)
    opens_at = models.TimeField(null=True, blank=True)
    closes_at = models.TimeField(null=True, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    website = models.URLField(blank=True)
    # The mall's own Instagram account (its posts and videos are shown on the site).
    instagram = models.URLField(blank=True)

    def __str__(self):
        return self.name_uz_lat


class Floor(UUIDModel):
    """One floor of the mall, with its SVG map and photos."""

    mall = models.ForeignKey(Mall, on_delete=models.PROTECT, related_name='floors')
    number = models.IntegerField(help_text='Example: -1 for basement, 0 for ground, 1, 2...')
    name_uz_lat = models.CharField(max_length=200)
    name_uz_cyr = models.CharField(max_length=200)
    name_ru = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200)
    # Required in all 4 languages. Shown as a small detail in search results.
    description_uz_lat = models.TextField()
    description_uz_cyr = models.TextField()
    description_ru = models.TextField()
    description_en = models.TextField()
    map_svg = models.FileField(
        upload_to='floors/maps/',
        blank=True,
        validators=[FileExtensionValidator(['svg']), validate_svg],
    )
    order = models.PositiveSmallIntegerField(default=0)
    # A floor stays hidden until its map is ready.
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ['order', 'number']
        constraints = [
            models.UniqueConstraint(fields=['mall', 'number'], name='unique_floor_number_per_mall'),
        ]

    def __str__(self):
        return self.name_uz_lat


class FloorPhoto(UUIDModel):
    """Many photos per floor."""

    floor = models.ForeignKey(Floor, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='floors/photos/')
    order = models.PositiveSmallIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'Photo {self.pk} of {self.floor}'


class Category(UUIDModel):
    """Groups shops for filtering, e.g. Clothing, Shoes, Cosmetics."""

    slug = models.SlugField(unique=True)
    name_uz_lat = models.CharField(max_length=100)
    name_uz_cyr = models.CharField(max_length=100)
    name_ru = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'slug']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name_uz_lat


class Shop(UUIDModel):
    """A shop card. Tenants manage their own shops; the mall admin creates them."""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'

    name_uz_lat = models.CharField(max_length=200)
    name_uz_cyr = models.CharField(max_length=200)
    name_ru = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200)
    description_uz_lat = models.TextField(blank=True)
    description_uz_cyr = models.TextField(blank=True)
    description_ru = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    slug = models.SlugField(unique=True, blank=True, help_text='Filled from the English name if empty.')
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name='shops')
    # The id of the shop's element in the floor SVG, so the map can highlight it.
    zone_id = models.CharField(max_length=50, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='shops')
    phone = models.CharField(max_length=20, blank=True)
    # Telegram username without @. Telegram is not the same as the phone field.
    telegram = models.CharField(max_length=64, blank=True)
    instagram = models.URLField(blank=True)
    website = models.URLField(blank=True)
    opens_at = models.TimeField(null=True, blank=True)
    closes_at = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PUBLISHED)
    # Soft delete: an inactive shop is hidden but its data (and history) stays.
    is_active = models.BooleanField(default=True)
    # Chosen by the mall for the home page. A tenant cannot set it.
    is_featured = models.BooleanField('featured', default=False)
    tenants = models.ManyToManyField(
        User,
        blank=True,
        related_name='shops',
        limit_choices_to={'role': User.Role.TENANT},
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name_uz_lat']

    def clean(self):
        texts = (self.description_uz_lat, self.description_uz_cyr, self.description_ru, self.description_en)
        if self.status == self.Status.PUBLISHED and not all(texts):
            raise ValidationError('Fill the description in all 4 languages before publishing the shop.')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name_en or self.name_uz_lat)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name_uz_lat


class Space(UUIDModel):
    """An empty shop place on a floor map that the mall wants to show. The mall admin marks it."""

    class Status(models.TextChoices):
        FOR_RENT = 'for_rent', 'For rent'
        OPENING_SOON = 'opening_soon', 'Opening soon'
        REPAIR = 'repair', 'Repair'

    floor = models.ForeignKey(Floor, on_delete=models.CASCADE, related_name='spaces')
    # The id of the place's element in the floor SVG, as in Shop.zone_id.
    zone_id = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.FOR_RENT)
    area_m2 = models.PositiveIntegerField('area, m²', null=True, blank=True)
    # Whom to call about this place. Empty = the mall's phone is shown.
    phone = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ['floor', 'zone_id']
        constraints = [
            models.UniqueConstraint(fields=['floor', 'zone_id'], name='unique_space_zone_per_floor'),
        ]

    def clean(self):
        # A shop the site shows (published and active) already holds the zone.
        if self.floor_id and Shop.objects.filter(
            floor_id=self.floor_id, zone_id=self.zone_id, status=Shop.Status.PUBLISHED, is_active=True,
        ).exists():
            raise ValidationError({'zone_id': 'A published shop is already in this zone on this floor.'})

    def __str__(self):
        return f'{self.floor}: {self.zone_id}'


class ShopPhoto(UUIDModel):
    """Many photos per shop, added over time."""

    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='shops/photos/')
    order = models.PositiveSmallIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'Photo {self.pk} of {self.shop}'


class Item(UUIDModel):
    """A product or a service sold in a shop."""

    class Kind(models.TextChoices):
        PRODUCT = 'product', 'Product'
        SERVICE = 'service', 'Service'

    class PriceType(models.TextChoices):
        FIXED = 'fixed', 'Fixed price'
        FROM = 'from', 'Price from'
        ASK = 'ask', 'Ask the shop'

    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='items')
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.PRODUCT)
    # ASSUMPTION (to confirm): uz-lat and ru are required, uz-cyr and en are optional.
    name_uz_lat = models.CharField(max_length=200)
    name_uz_cyr = models.CharField(max_length=200, blank=True)
    name_ru = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='items/', blank=True, validators=[validate_image_size])
    price_type = models.CharField(max_length=10, choices=PriceType.choices, default=PriceType.FIXED)
    # Whole sums only (no decimals), so no rounding errors.
    price = models.PositiveIntegerField(null=True, blank=True)
    # Shop-approved count of items ready to sell. Not the warehouse stock: some goods
    # are in stock but not ready for sale. Empty = the shop has not set a count.
    sellable_quantity = models.PositiveIntegerField(null=True, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name_uz_lat']

    def clean(self):
        if self.sellable_quantity == 0 and self.is_available:
            raise ValidationError({'is_available': 'Set is_available to No when nothing is ready to sell.'})
        if self.price_type == self.PriceType.ASK and self.price is not None:
            raise ValidationError({'price': "Leave the price empty when the price type is 'Ask the shop'."})
        if self.price_type != self.PriceType.ASK and self.price is None:
            raise ValidationError({'price': "Enter a price, or choose 'Ask the shop'."})

    def __str__(self):
        return self.name_uz_lat


class PromotionQuerySet(models.QuerySet):
    def active(self, now=None):
        """Promotions that are published and running now. Expired ones drop out by themselves."""
        now = now or timezone.now()
        return self.filter(
            status=Promotion.Status.PUBLISHED,
            starts_at__lte=now,
            ends_at__gt=now,
        )


class Promotion(UUIDModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'

    class ChannelStatus(models.TextChoices):
        """The Telegram channel only: the website shows a published promotion at once."""

        NONE = 'none', 'Not asked'
        PENDING = 'pending', 'Waiting for the tenant'
        APPROVED = 'approved', 'Being posted'
        REJECTED = 'rejected', 'Not posted'
        POSTED = 'posted', 'Posted'

    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='promotions')
    items = models.ManyToManyField(Item, blank=True, related_name='promotions')
    title_uz_lat = models.CharField(max_length=200)
    title_uz_cyr = models.CharField(max_length=200)
    title_ru = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200)
    discount_percent = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    banner = models.ImageField(upload_to='promotions/banners/', blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PUBLISHED)
    channel_status = models.CharField(max_length=10, choices=ChannelStatus.choices, default=ChannelStatus.NONE)
    # When the promotion was posted to the Telegram channel (empty = not posted yet).
    channel_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PromotionQuerySet.as_manager()

    class Meta:
        ordering = ['-starts_at']

    def clean(self):
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError({'ends_at': 'The end time must be after the start time.'})

    def save(self, *args, **kwargs):
        """Publishing a promotion (new, or from draft) asks the shop's tenants about the channel.

        QuerySet.update() and fixtures do not call save(), so they ask nothing.
        """
        from .notifications import request_channel_approval  # here: notifications imports this module

        with transaction.atomic():
            old_status = None
            if not self._state.adding:
                old_status = Promotion.objects.filter(pk=self.pk).values_list('status', flat=True).first()
            ask = (
                self.status == self.Status.PUBLISHED
                and old_status != self.Status.PUBLISHED
                and self.channel_status == self.ChannelStatus.NONE
            )
            if ask:
                self.channel_status = self.ChannelStatus.PENDING
                if kwargs.get('update_fields') is not None:
                    kwargs['update_fields'] = {*kwargs['update_fields'], 'channel_status'}
            super().save(*args, **kwargs)
            if ask:
                request_channel_approval(self)

    def __str__(self):
        return self.title_uz_lat


class InstagramPost(UUIDModel):
    """A link to an Instagram post or video, shown on the site.

    Belongs to the mall (its own account) or to one shop. Not both.
    """

    class Kind(models.TextChoices):
        POST = 'post', 'Post'
        VIDEO = 'video', 'Video'

    mall = models.ForeignKey(Mall, on_delete=models.CASCADE, null=True, blank=True, related_name='instagram_posts')
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, null=True, blank=True, related_name='instagram_posts')
    url = models.URLField(validators=[validate_instagram_url])
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.POST)
    cover = models.ImageField(upload_to='instagram/covers/', blank=True, validators=[validate_cover_size])
    title_uz_lat = models.CharField(max_length=120, blank=True)
    title_uz_cyr = models.CharField(max_length=120, blank=True)
    title_ru = models.CharField(max_length=120, blank=True)
    title_en = models.CharField(max_length=120, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def clean(self):
        if bool(self.mall) == bool(self.shop):
            raise ValidationError('Choose exactly one owner: the mall or a shop.')

    def __str__(self):
        return self.url


class Notification(UUIDModel):
    """A message sent (or to be sent) to a user through a channel.

    The sending itself is built in Stage 6; this table keeps the history.
    """

    class Channel(models.TextChoices):
        TELEGRAM = 'telegram', 'Telegram'
        EMAIL = 'email', 'Email'
        WEB = 'web', 'Website'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SENT = 'sent', 'Sent'
        FAILED = 'failed', 'Failed'

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    channel = models.CharField(max_length=20, choices=Channel.choices)
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    promotion = models.ForeignKey(
        Promotion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    # The order this message is about (string name: Order is defined further down).
    order = models.ForeignKey('Order', on_delete=models.SET_NULL, null=True, blank=True, related_name='notifications')
    attempts = models.PositiveSmallIntegerField(default=0)
    next_attempt_at = models.DateTimeField(default=timezone.now)  # not sent before this time
    last_error = models.CharField(max_length=300, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    # Sent to this chat (the mall channel) instead of the user's own chat.
    chat_id = models.CharField(max_length=64, blank=True, default='')
    # Inline buttons under the message: rows of {"text": ..., "callback_data": ...}.
    buttons = models.JSONField(blank=True, default=list)
    # A failed message: when the mall admins were told. Alerts carry it from the start, so
    # a failed alert never raises another alert.
    alerted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.channel}: {self.title}'


class Cart(UUIDModel):
    """One cart per customer. Stored in the database, so it follows the customer to any device."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Cart of {self.user}'


class CartItem(UUIDModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='lines')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='cart_lines')
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['cart', 'item'], name='unique_item_per_cart'),
        ]

    def __str__(self):
        return f'{self.quantity} x {self.item}'


class Order(UUIDModel):
    """One order per shop. A checkout with products from 3 shops makes 3 orders."""

    class Status(models.TextChoices):
        NEW = 'new', 'New'
        ACCEPTED = 'accepted', 'Accepted by the shop'
        READY = 'ready', 'Ready'
        DONE = 'done', 'Done'
        CANCELLED = 'cancelled', 'Cancelled'

    number = models.CharField(max_length=12, unique=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders')
    shop = models.ForeignKey(Shop, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    # Snapshot of the buyer's contact at checkout time (the profile may change later).
    buyer_phone = models.CharField(max_length=20, blank=True)
    buyer_email = models.EmailField(blank=True)
    # Sum of the priced lines. Lines with "ask the shop" are not in the sum.
    total = models.PositiveIntegerField(default=0)
    has_unpriced_items = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.number

    def save(self, *args, **kwargs):
        """A status change also writes the buyer's message, in the same transaction.

        Note: QuerySet.update() does not call save(), so it sends no message.
        """
        from .notifications import notify_order_status  # here: notifications imports this module

        with transaction.atomic():
            old_status = None
            if not self._state.adding:
                old_status = Order.objects.filter(pk=self.pk).values_list('status', flat=True).first()
            super().save(*args, **kwargs)
            if old_status is not None and old_status != self.status:
                notify_order_status(self)


class OrderItem(UUIDModel):
    """A line of an order. Name and price are copied, so later changes do not rewrite history."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='lines')
    item = models.ForeignKey(Item, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_lines')
    # The name is copied in all 4 languages at checkout, so the order still has a name
    # after the item is deleted, and the buyer sees it in their own language (decisions 2026-12-22).
    name_uz_lat = models.CharField(max_length=200)
    name_uz_cyr = models.CharField(max_length=200, blank=True)
    name_ru = models.CharField(max_length=200, blank=True)
    name_en = models.CharField(max_length=200, blank=True)
    unit_price = models.PositiveIntegerField(null=True, blank=True)  # None = ask the shop
    price_type = models.CharField(max_length=10)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f'{self.quantity} x {self.name_uz_lat}'


class TelegramLinkCode(UUIDModel):
    """One-time code that links a website account to the Telegram bot.

    Flow: the site creates the code and opens t.me/<bot>?start=<code>; the bot
    receives it, asks for the contact, and checks the phone against the account.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='telegram_link_codes')
    code = models.CharField(max_length=32, unique=True)
    expires_at = models.DateTimeField()
    telegram_id = models.BigIntegerField(null=True, blank=True)  # set when the bot receives the code
    used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Link code for {self.user}'


class BotProfile(UUIDModel):
    """Bot settings of one Telegram user. Not tied to User: the language is chosen before linking."""

    telegram_id = models.BigIntegerField(unique=True)
    language = models.CharField(
        max_length=6,
        choices=[('uz-lat', 'O‘zbekcha'), ('uz-cyr', 'Ўзбекча'), ('ru', 'Русский'), ('en', 'English')],
        default='uz-lat',
    )
    # Order status messages. Codes and answers from the admin are always sent.
    order_updates = models.BooleanField(default=True)
    # Set by /start reset: until then a shared contact asks for a password reset code.
    reset_until = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.telegram_id}: {self.language}'


class SupportMessage(UUIDModel):
    """A shopper's message to the mall admins, or an admin's answer. History is kept."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_messages')  # the shopper
    ref = models.CharField(max_length=10, db_index=True)  # one conversation: question and answers
    text = models.TextField()
    answered_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='support_answers',
    )  # empty = written by the shopper
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'#{self.ref}'


class VerificationCode(UUIDModel):
    """A 6-digit code the user types on the website (rules in core/codes.py). Only its hash is kept."""

    class Purpose(models.TextChoices):
        VERIFY_PHONE = 'verify_phone', 'Verify phone'
        CHECKOUT = 'checkout', 'Checkout'
        PASSWORD_RESET = 'password_reset', 'Password reset'
        LINK_STAFF = 'link_staff', 'Link a tenant or admin'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verification_codes')
    purpose = models.CharField(max_length=20, choices=Purpose.choices)
    code_hash = models.CharField(max_length=64)
    telegram_id = models.BigIntegerField(null=True, blank=True)  # to be linked when the phone code is entered
    attempts = models.PositiveSmallIntegerField(default=0)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.purpose} code for {self.user}'



def exactly_one(*fields):
    """A database rule: exactly one of these foreign keys is filled."""
    condition = models.Q()
    for chosen in fields:
        condition |= models.Q(**{f'{name}__isnull': name != chosen for name in fields})
    return condition


TARGETS = ('mall', 'shop', 'item')


class Video(UUIDModel):
    """A video of the mall, a shop or an item: an uploaded MP4 or a YouTube / Instagram link."""

    mall = models.ForeignKey(Mall, on_delete=models.CASCADE, null=True, blank=True, related_name='videos')
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, null=True, blank=True, related_name='videos')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, null=True, blank=True, related_name='videos')
    file = models.FileField(upload_to='videos/', blank=True, validators=[validate_video_file])
    url = models.URLField(blank=True, validators=[validate_video_url])
    title_uz_lat = models.CharField(max_length=120, blank=True)
    title_uz_cyr = models.CharField(max_length=120, blank=True)
    title_ru = models.CharField(max_length=120, blank=True)
    title_en = models.CharField(max_length=120, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'created_at']
        constraints = [models.CheckConstraint(condition=exactly_one(*TARGETS), name='video_one_target')]

    def clean(self):
        if bool(self.file) == bool(self.url):
            raise ValidationError('Upload a file or give a link: exactly one of them.')

    def __str__(self):
        return self.title_uz_lat or self.url or str(self.file)


class Commentary(UUIDModel):
    """What a verified user says about the mall, a shop or an item. The rating is optional."""

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commentaries')
    mall = models.ForeignKey(Mall, on_delete=models.CASCADE, null=True, blank=True, related_name='commentaries')
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, null=True, blank=True, related_name='commentaries')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, null=True, blank=True, related_name='commentaries')
    text = models.TextField(max_length=1000)
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    reply = models.TextField(max_length=1000, blank=True)  # the shop's answer
    replied_at = models.DateTimeField(null=True, blank=True)
    is_hidden = models.BooleanField(default=False)  # the row is kept
    # A tenant's complaint about this commentary. Only a superuser decides what happens.
    complaint = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'commentaries'
        constraints = [
            models.CheckConstraint(condition=exactly_one(*TARGETS), name='commentary_one_target'),
            models.CheckConstraint(
                condition=models.Q(rating__isnull=True) | models.Q(rating__gte=1, rating__lte=5),
                name='commentary_rating_range'),
        ] + [
            # One rated commentary per person and target.
            models.UniqueConstraint(
                fields=['author', target], condition=models.Q(rating__isnull=False),
                name=f'one_rating_per_author_and_{target}')
            for target in TARGETS
        ]

    def save(self, *args, **kwargs):
        # The time of the shop's answer, wherever the answer was written.
        if self.reply and self.replied_at is None:
            self.replied_at = timezone.now()
        elif not self.reply:
            self.replied_at = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.text[:50]


class MallPhoto(UUIDModel):
    """Photos of the mall itself."""

    mall = models.ForeignKey(Mall, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='mall/photos/')
    order = models.PositiveSmallIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'uploaded_at']

    def __str__(self):
        return f'Photo of {self.mall}'


class News(UUIDModel):
    """The mall's own news, shown on the website."""

    mall = models.ForeignKey(Mall, on_delete=models.CASCADE, related_name='news')
    title_uz_lat = models.CharField(max_length=200)
    title_uz_cyr = models.CharField(max_length=200, blank=True)
    title_ru = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200, blank=True)
    text_uz_lat = models.TextField()
    text_uz_cyr = models.TextField(blank=True)
    text_ru = models.TextField()
    text_en = models.TextField(blank=True)
    image = models.ImageField(upload_to='mall/news/', blank=True)
    is_published = models.BooleanField(default=True)
    published_at = models.DateTimeField(default=timezone.now, help_text='Shown from this time.')

    class Meta:
        ordering = ['-published_at']
        verbose_name_plural = 'news'

    def __str__(self):
        return self.title_uz_lat
