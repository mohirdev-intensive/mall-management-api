from django.conf import settings
from django.test.runner import DiscoverRunner


class TestRunner(DiscoverRunner):
    """Tests sign staff in with force_login, so the second factor is off here.

    The tests of the second factor itself turn it on (core/tests/test_admin_2fa.py).
    """

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        settings.ADMIN_2FA = False
