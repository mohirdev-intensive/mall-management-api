from django.db import IntegrityError, transaction
from django.test import TestCase

from core.models import User


class UserRoleTests(TestCase):
    """The role field decides both the role and whether the user is staff (admin login)."""

    def test_new_user_is_customer_and_not_staff(self):
        user = User.objects.create_user(username='ali', password='x-test-pass-123')

        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertFalse(user.is_staff)

    def test_tenant_role_makes_user_staff(self):
        user = User.objects.create_user(username='tenant1', password='x-test-pass-123', role=User.Role.TENANT)

        self.assertTrue(user.is_staff)

    def test_changing_role_back_to_customer_removes_staff(self):
        user = User.objects.create_user(username='tenant2', password='x-test-pass-123', role=User.Role.TENANT)

        user.role = User.Role.CUSTOMER
        user.save()
        user.refresh_from_db()

        self.assertFalse(user.is_staff)

    def test_superuser_is_always_admin(self):
        # Even if someone passes role=customer, a superuser ends up as admin.
        admin = User.objects.create_superuser(username='boss', email='', password='x-test-pass-123', role=User.Role.CUSTOMER)

        self.assertEqual(admin.role, User.Role.ADMIN)
        self.assertTrue(admin.is_staff)

    def test_roles_get_listed_permissions_and_only_the_superuser_gets_everything(self):
        admin = User.objects.create_user(username='adm', password='x-test-pass-123', role=User.Role.ADMIN)
        boss = User.objects.create_superuser(username='root', email='', password='x-test-pass-123')
        customer = User.objects.create_user(username='cst', password='x-test-pass-123')

        self.assertTrue(admin.has_perm('core.change_mall'))
        for permission in ('core.change_item', 'core.change_promotion', 'core.view_order', 'core.delete_shop'):
            self.assertFalse(admin.has_perm(permission), permission)
            self.assertTrue(boss.has_perm(permission), permission)
        self.assertFalse(customer.has_perm('core.change_mall'))

    def test_phone_must_be_unique_when_set(self):
        User.objects.create_user(username='a', password='x-test-pass-123', phone='+998901112233')

        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username='b', password='x-test-pass-123', phone='+998901112233')

    def test_many_users_without_phone_are_allowed(self):
        # Admins may have no phone, so NULL must not count as a duplicate.
        User.objects.create_user(username='c', password='x-test-pass-123')
        User.objects.create_user(username='d', password='x-test-pass-123')

        self.assertEqual(User.objects.filter(phone__isnull=True).count(), 2)
