from django.urls import include, path

from core.admin import mall_admin_site, tenant_admin_site

urlpatterns = [
    path('admin/', mall_admin_site.urls),
    path('tenant/', tenant_admin_site.urls),
    path('api/v1/', include('core.urls')),
]
