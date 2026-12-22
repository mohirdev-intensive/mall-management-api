from django.contrib import admin
from django.contrib.admin import AdminSite
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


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

    Models are registered on this site only when they are safe for tenants.
    A model that is not registered here cannot be reached from this site at all.
    """

    site_header = 'Tenant console'
    site_title = 'Tenant console'
    index_title = 'My shop'

    def has_permission(self, request):
        user = request.user
        return user.is_authenticated and user.is_active and user.role in (
            User.Role.TENANT,
            User.Role.ADMIN,
        )


mall_admin_site = MallAdminSite(name='mall_admin')
tenant_admin_site = TenantAdminSite(name='tenant_admin')


@admin.register(User, site=mall_admin_site)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Mall', {'fields': ('role', 'phone')}),
    )
    # is_staff is calculated from role in User.save(), so it is shown but not edited.
    readonly_fields = ('is_staff',)
    list_display = ('username', 'role', 'phone', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'phone', 'email')
