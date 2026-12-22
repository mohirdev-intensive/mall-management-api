from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from core.admin import mall_admin_site, tenant_admin_site

urlpatterns = [
    path('admin/', mall_admin_site.urls),
    path('tenant/', tenant_admin_site.urls),
    path('api/v1/', include('core.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
