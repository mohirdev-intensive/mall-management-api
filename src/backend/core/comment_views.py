"""One product, and what users say about the mall, a shop or a product.

Anyone reads. A verified user writes. Stars for a shop or a product need a finished order.
The author's phone is never shown.
"""

from django.db import IntegrityError, transaction
from rest_framework import generics, serializers, status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import AllowAny, BasePermission, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .notifications import notify_new_commentary
from .models import Commentary, Item, Mall, Order, Shop
from .serializers import DEFAULT_LANGUAGE, ItemDetailSerializer

ANONYMOUS_NAME = {'uz-lat': 'Xaridor', 'uz-cyr': 'Харидор', 'ru': 'Покупатель', 'en': 'Customer'}


def visible_shops():
    return Shop.objects.filter(is_active=True, status=Shop.Status.PUBLISHED, floor__is_published=True)


def visible_items():
    return Item.objects.filter(
        shop__is_active=True, shop__status=Shop.Status.PUBLISHED, shop__floor__is_published=True,
    ).select_related('shop')


class ItemDetailView(generics.RetrieveAPIView):
    """GET /api/v1/items/<id>/"""

    serializer_class = ItemDetailSerializer

    def get_queryset(self):
        return visible_items()


def buyers_among(target, author_ids):
    """Which of these users finished an order of this shop or item. The mall has no orders."""
    orders = Order.objects.filter(status=Order.Status.DONE, user_id__in=author_ids)
    if isinstance(target, Shop):
        orders = orders.filter(shop=target)
    elif isinstance(target, Item):
        orders = orders.filter(lines__item=target)
    else:
        return set()
    return set(orders.values_list('user_id', flat=True))


class CommentarySerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    is_buyer = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = Commentary
        fields = ['id', 'author', 'rating', 'text', 'is_buyer', 'is_mine', 'reply', 'replied_at',
                  'created_at', 'updated_at']

    def get_author(self, obj) -> str:
        lang = self.context['request'].query_params.get('lang', DEFAULT_LANGUAGE)
        return obj.author.first_name or ANONYMOUS_NAME.get(lang, ANONYMOUS_NAME[DEFAULT_LANGUAGE])

    def get_is_buyer(self, obj) -> bool:
        return obj.author_id in self.context['buyers']

    def get_is_mine(self, obj) -> bool:
        return obj.author_id == self.context['request'].user.pk


class CommentaryWriteSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=1000)
    rating = serializers.IntegerField(min_value=1, max_value=5, required=False, allow_null=True)


class ReadOrVerified(BasePermission):
    message = 'Verify your phone (Telegram bot) or your email before you write.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and user.is_verified_buyer)


class WriteThrottle(ScopedRateThrottle):
    """Limits writing only; reading keeps the general limit."""

    def allow_request(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return super().allow_request(request, view)


def check_rating(user, target, rating, current=None):
    if rating is None:
        return
    if not isinstance(target, Mall) and not buyers_among(target, [user.pk]):
        raise ValidationError({'rating': 'Stars are for buyers: finish an order here first.'})
    others = target.commentaries.filter(author=user, rating__isnull=False)
    if current is not None:
        others = others.exclude(pk=current.pk)
    if others.exists():
        raise ValidationError({'rating': 'You already rated this. Change your earlier commentary.'})


def answer(commentary, request, target, code=status.HTTP_200_OK):
    context = {'request': request, 'buyers': buyers_among(target, [commentary.author_id])}
    return Response(CommentarySerializer(commentary, context=context).data, status=code)


class CommentaryListView(generics.ListAPIView):
    """GET and POST the commentaries of one target. Subclasses say which target."""

    serializer_class = CommentarySerializer
    permission_classes = [ReadOrVerified]
    throttle_classes = [WriteThrottle]
    throttle_scope = 'comment'
    target_field = ''

    def get_target(self):
        raise NotImplementedError

    def list(self, request, *args, **kwargs):
        target = self.get_target()
        query = target.commentaries.filter(is_hidden=False).select_related('author').order_by('-created_at', 'pk')
        page = self.paginate_queryset(query)
        context = {'request': request, 'buyers': buyers_among(target, [c.author_id for c in page])}
        return self.get_paginated_response(CommentarySerializer(page, many=True, context=context).data)

    def post(self, request, *args, **kwargs):
        target = self.get_target()
        data = CommentaryWriteSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        rating = data.validated_data.get('rating')
        check_rating(request.user, target, rating)
        try:
            with transaction.atomic():
                commentary = Commentary.objects.create(
                    author=request.user, text=data.validated_data['text'], rating=rating,
                    **{self.target_field: target})
                notify_new_commentary(commentary)
        except IntegrityError:  # two requests at once: the database rule wins
            raise ValidationError({'rating': 'You already rated this.'})
        return answer(commentary, request, target, status.HTTP_201_CREATED)


class MallCommentaryView(CommentaryListView):
    target_field = 'mall'

    def get_target(self):
        mall = Mall.objects.first()
        if mall is None:
            raise NotFound('The mall is not set up yet.')
        return mall


class ShopCommentaryView(CommentaryListView):
    target_field = 'shop'

    def get_target(self):
        shop = visible_shops().filter(slug=self.kwargs['slug']).first()
        if shop is None:
            raise NotFound('Shop not found.')
        return shop


class ItemCommentaryView(CommentaryListView):
    target_field = 'item'

    def get_target(self):
        item = visible_items().filter(pk=self.kwargs['pk']).first()
        if item is None:
            raise NotFound('Item not found.')
        return item


class CommentaryDetailView(APIView):
    """PATCH and DELETE your own commentary. A hidden one cannot be changed or removed by its author."""

    permission_classes = [ReadOrVerified]
    throttle_classes = [WriteThrottle]
    throttle_scope = 'comment'

    def _own(self, request, pk):
        commentary = Commentary.objects.filter(pk=pk, author=request.user, is_hidden=False).first()
        if commentary is None:
            raise NotFound('Commentary not found.')
        return commentary

    def patch(self, request, pk):
        commentary = self._own(request, pk)
        target = commentary.mall or commentary.shop or commentary.item
        data = CommentaryWriteSerializer(data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        if 'rating' in data.validated_data:
            if data.validated_data['rating'] != commentary.rating:
                check_rating(request.user, target, data.validated_data['rating'], current=commentary)
            commentary.rating = data.validated_data['rating']
        if data.validated_data.get('text', commentary.text) != commentary.text:
            commentary.text = data.validated_data['text']
            commentary.reply = ''  # the shop answered other words
        commentary.save()
        return answer(commentary, request, target)

    def delete(self, request, pk):
        self._own(request, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
