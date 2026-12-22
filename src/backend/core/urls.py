from django.urls import path

from . import catalog_views, views

urlpatterns = [
    path('health/', views.health, name='health'),
    path('mall/', catalog_views.MallView.as_view(), name='mall'),
    path('categories/', catalog_views.CategoryListView.as_view(), name='categories'),
    path('floors/', catalog_views.FloorListView.as_view(), name='floors'),
    path('shops/', catalog_views.ShopListView.as_view(), name='shops'),
    path('shops/<slug:slug>/', catalog_views.ShopDetailView.as_view(), name='shop-detail'),
    path('promotions/', catalog_views.PromotionListView.as_view(), name='promotions'),
    path('instagram/', catalog_views.InstagramPostListView.as_view(), name='instagram'),
]
