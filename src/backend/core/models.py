from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """The one user table for customers, tenants and mall admins.

    Role decides what a person may do:
    - customer: registers themselves, shops and reads the catalog (no admin access)
    - tenant: logs in to the tenant admin site and manages their own shop's items
    - admin: logs in to the mall admin site and manages everything

    Tenant and admin roles are set only by an existing admin, in the Django admin.
    """

    class Role(models.TextChoices):
        CUSTOMER = 'customer', 'Customer'
        TENANT = 'tenant', 'Tenant'
        ADMIN = 'admin', 'Admin'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    # Null is allowed (admins may have no phone); PostgreSQL lets many rows have NULL.
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        # Superusers are always admins, so createsuperuser cannot create a "customer" superuser.
        if self.is_superuser:
            self.role = self.Role.ADMIN
        # is_staff follows the role. Only tenants and admins may reach an admin site.
        self.is_staff = self.role in (self.Role.TENANT, self.Role.ADMIN)
        super().save(*args, **kwargs)

    def has_perm(self, perm, obj=None):
        # The admin role may do everything on the mall admin site. Tenants get model
        # permissions one by one (added later), so this is not a superuser shortcut.
        if self.is_active and self.role == self.Role.ADMIN:
            return True
        return super().has_perm(perm, obj)
