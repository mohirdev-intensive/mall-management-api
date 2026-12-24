from django.contrib.auth.backends import BaseBackend

from .models import User
from .phone import normalize_phone


class PhoneBackend(BaseBackend):
    """Login with phone + password, for customers.

    Django's admin keeps using username (ModelBackend). This backend only answers
    when it is called with phone=... and password=...
    """

    def authenticate(self, request, phone=None, password=None, **kwargs):
        normalized = normalize_phone(phone)
        if normalized is None or password is None:
            return None
        user = User.objects.filter(phone=normalized).first()
        if user is None:
            # Run the password hasher anyway, so a missing phone is not faster to detect.
            User().set_password(password)
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        # Same rule as Django's ModelBackend: inactive users cannot log in.
        return user.is_active

    def get_user(self, user_id):
        user = User.objects.filter(pk=user_id).first()
        return user if user and self.user_can_authenticate(user) else None
