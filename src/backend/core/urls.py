from django.urls import path

from . import api_schema  # noqa: F401 - adds the OpenAPI descriptions to the views
from . import auth_views, catalog_views, order_views, views

urlpatterns = [
    path('health/', views.health, name='health'),
    path('mall/', catalog_views.MallView.as_view(), name='mall'),
    path('categories/', catalog_views.CategoryListView.as_view(), name='categories'),
    path('floors/', catalog_views.FloorListView.as_view(), name='floors'),
    path('shops/', catalog_views.ShopListView.as_view(), name='shops'),
    path('shops/<slug:slug>/', catalog_views.ShopDetailView.as_view(), name='shop-detail'),
    path('promotions/', catalog_views.PromotionListView.as_view(), name='promotions'),
    path('instagram/', catalog_views.InstagramPostListView.as_view(), name='instagram'),
    path('auth/register/', auth_views.RegisterView.as_view(), name='auth-register'),
    path('auth/login/', auth_views.LoginView.as_view(), name='auth-login'),
    path('auth/refresh/', auth_views.RefreshView.as_view(), name='auth-refresh'),
    path('auth/logout/', auth_views.LogoutView.as_view(), name='auth-logout'),
    path('auth/me/', auth_views.MeView.as_view(), name='auth-me'),
    path('auth/telegram/link/', auth_views.TelegramLinkView.as_view(), name='auth-telegram-link'),
    path('auth/telegram/verify/', auth_views.TelegramVerifyView.as_view(), name='auth-telegram-verify'),
    path('auth/password/reset/telegram/', auth_views.TelegramPasswordResetRequestView.as_view(), name='auth-password-telegram'),
    path('auth/password/reset/telegram/confirm/', auth_views.TelegramPasswordResetConfirmView.as_view(), name='auth-password-telegram-confirm'),
    path('auth/email/verify/request/', auth_views.EmailVerificationRequestView.as_view(), name='auth-email-request'),
    path('auth/email/verify/confirm/', auth_views.EmailVerificationConfirmView.as_view(), name='auth-email-confirm'),
    path('auth/password/reset/', auth_views.PasswordResetRequestView.as_view(), name='auth-password-reset'),
    path('auth/password/reset/confirm/', auth_views.PasswordResetConfirmView.as_view(), name='auth-password-confirm'),
    path('cart/', order_views.CartView.as_view(), name='cart'),
    path('cart/items/', order_views.CartItemsView.as_view(), name='cart-items'),
    path('cart/items/<uuid:item_id>/', order_views.CartItemDetailView.as_view(), name='cart-item'),
    path('cart/checkout/code/', order_views.CheckoutCodeView.as_view(), name='cart-checkout-code'),
    path('cart/checkout/', order_views.CheckoutView.as_view(), name='cart-checkout'),
    path('orders/', order_views.OrderListView.as_view(), name='orders'),
    path('orders/<uuid:pk>/', order_views.OrderDetailView.as_view(), name='order-detail'),
]
