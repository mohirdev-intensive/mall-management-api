from django.contrib.auth.tokens import PasswordResetTokenGenerator


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Token for the "confirm your email" link.

    The hash includes the email address, its verified flag and the password hash, so a link
    stops working when the email changes, after it is used, or after a password reset.
    """

    key_salt = 'core.tokens.EmailVerificationTokenGenerator'

    def _make_hash_value(self, user, timestamp):
        return f'{user.pk}{user.password}{user.email}{user.email_verified}{timestamp}'


email_verification_token = EmailVerificationTokenGenerator()
