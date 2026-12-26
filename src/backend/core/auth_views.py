"""Accounts for customers: register, login (phone + password), logout, profile,
email verification and password reset.

Every answer that could reveal whether a phone or email exists is kept generic.
"""

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import codes
from .code_delivery import DeliveryError, send_code
from .models import User
from .phone import normalize_phone
from .telegram import apply_bot_reset
from .tokens import email_verification_token

GENERIC_LOGIN_ERROR = 'Phone or password is wrong.'
WRONG_CODE = 'The code is wrong or expired.'


def user_summary(user):
    return {
        'id': user.pk,
        'name': user.first_name,
        'phone': user.phone,
        'email': user.email,
        'role': user.role,
        'phone_verified': user.phone_verified,
        'email_verified': user.email_verified,
        'telegram_linked': user.telegram_id is not None,
        'can_buy': user.is_verified_buyer,
    }


class AuthThrottleMixin:
    """Login, register and reset are the easiest targets for guessing: 10 per minute."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'


REFRESH_COOKIE = 'refresh_token'
REFRESH_COOKIE_PATH = '/api/v1/auth/'  # the cookie is sent only to the auth endpoints


def _set_refresh_cookie(response, refresh_token):
    """The refresh token goes in an httpOnly cookie: JavaScript cannot read it (protects against XSS)."""
    response.set_cookie(
        REFRESH_COOKIE,
        str(refresh_token),
        max_age=int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        # The React site is on another domain, so the cookie must be allowed cross-site (production).
        samesite='None' if not settings.DEBUG else 'Lax',
        path=REFRESH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response):
    response.delete_cookie(REFRESH_COOKIE, path=REFRESH_COOKIE_PATH, samesite='None' if not settings.DEBUG else 'Lax')


def _login_response(user, status_code=status.HTTP_200_OK):
    """User summary + a short-lived access token in the body. The refresh token goes in the cookie."""
    refresh = RefreshToken.for_user(user)
    response = Response({**user_summary(user), 'access': str(refresh.access_token)}, status=status_code)
    _set_refresh_cookie(response, refresh)
    return response


class RegisterSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)
    password = serializers.CharField(write_only=True, min_length=8, max_length=128)
    email = serializers.EmailField(required=False, allow_blank=True, default='')
    name = serializers.CharField(max_length=50, required=False, allow_blank=True, default='')

    def validate_phone(self, value):
        normalized = normalize_phone(value)
        if normalized is None:
            raise serializers.ValidationError('Enter a valid phone number, for example +998901234567.')
        if User.objects.filter(phone=normalized).exists():
            raise serializers.ValidationError('This phone number is already registered.')
        return normalized

    def validate_email(self, value):
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('This email is already used.')
        return value

    def validate(self, attrs):
        user = User(phone=attrs['phone'], email=attrs.get('email', ''))
        try:
            validate_password(attrs['password'], user=user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': list(error.messages)})
        return attrs


class RegisterView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/register/ — a new customer. The role is always customer."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = User(
            username=data['phone'],  # unique, and a readable login name for the admin
            phone=data['phone'],
            email=data.get('email', ''),
            first_name=data['name'],
            role=User.Role.CUSTOMER,  # never taken from the request
        )
        user.set_password(data['password'])
        user.save()

        if user.email:
            _send_verification_email(user)
        return _login_response(user, status.HTTP_201_CREATED)


class LoginView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/login/ with {phone, password}."""

    permission_classes = [AllowAny]

    def post(self, request):
        phone = normalize_phone(request.data.get('phone', ''))
        password = request.data.get('password', '')
        user = authenticate(request, phone=phone or '', password=password)
        if user is None:
            return Response({'detail': GENERIC_LOGIN_ERROR}, status=status.HTTP_400_BAD_REQUEST)
        return _login_response(user)


class RefreshView(APIView):
    """POST /api/v1/auth/refresh/ — new access token from the refresh cookie (the token is rotated).

    Cross-site POSTs cannot send a custom header without a CORS preflight, so requiring
    X-Requested-With blocks a forged request from another website.
    """

    permission_classes = [AllowAny]
    throttle_classes = []

    def post(self, request):
        if 'HTTP_X_REQUESTED_WITH' not in request.META:
            return Response({'detail': 'Missing header.'}, status=status.HTTP_403_FORBIDDEN)
        token = request.COOKIES.get(REFRESH_COOKIE)
        if not token:
            return Response({'detail': 'Not logged in.'}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = TokenRefreshSerializer(data={'refresh': token})
        try:
            serializer.is_valid(raise_exception=True)
        except (InvalidToken, TokenError):
            response = Response({'detail': 'Session expired. Log in again.'}, status=status.HTTP_401_UNAUTHORIZED)
            _clear_refresh_cookie(response)
            return response
        data = serializer.validated_data
        response = Response({'access': data['access']})
        _set_refresh_cookie(response, data['refresh'])
        return response


class LogoutView(APIView):
    """POST /api/v1/auth/logout/ — blacklists the refresh token and clears the cookie."""

    permission_classes = [AllowAny]

    def post(self, request):
        token = request.COOKIES.get(REFRESH_COOKIE)
        if token:
            try:
                RefreshToken(token).blacklist()
            except TokenError:
                pass  # already expired or blacklisted: logging out is still fine
        response = Response({'detail': 'logged out'})
        _clear_refresh_cookie(response)
        return response


class NameSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50, allow_blank=True)


class MeView(APIView):
    """GET /api/v1/auth/me/ — who is logged in and what is verified."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(user_summary(request.user))

    def patch(self, request):
        """Change the name shown next to the user's commentaries. Nothing else can be changed here."""
        data = NameSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        request.user.first_name = data.validated_data['name']
        request.user.save(update_fields=['first_name'])
        return Response(user_summary(request.user))


def _send_verification_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = email_verification_token.make_token(user)
    link = f'{settings.FRONTEND_URL}/verify-email?uid={uid}&token={token}'
    send_mail(
        subject='Confirm your email',
        message=f'Open this link to confirm your email: {link}\nIf you did not register, ignore this message.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )


class EmailVerificationRequestView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/email/verify/request/ — send the link to the email on the account."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if not user.email:
            return Response({'detail': 'Add an email to your account first.'}, status=status.HTTP_400_BAD_REQUEST)
        if not user.email_verified:
            _send_verification_email(user)
        return Response({'detail': 'If the email is not confirmed yet, a link was sent.'})


class EmailVerificationConfirmView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/email/verify/confirm/ with {uid, token}."""

    permission_classes = [AllowAny]

    def post(self, request):
        user = _user_from_uid(request.data.get('uid', ''))
        token = request.data.get('token', '')
        if user is None or not email_verification_token.check_token(user, token):
            return Response({'detail': 'The link is wrong or expired.'}, status=status.HTTP_400_BAD_REQUEST)
        user.email_verified = True
        user.save(update_fields=['email_verified'])
        return Response(user_summary(user))


class PasswordResetRequestView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/password/reset/ with {email}.

    Always answers the same way, so it does not reveal which emails exist.
    Only a verified email gets a link (decisions 2026-12-22). Telegram reset comes in Stage 6.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').strip()
        user = User.objects.filter(email__iexact=email, email_verified=True).first() if email else None
        if user is not None:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f'{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}'
            send_mail(
                subject='Reset your password',
                message=f'Open this link to set a new password (valid for a limited time): {link}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
            )
        return Response({'detail': 'If this email is verified, a link was sent.'})


class PasswordResetConfirmView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/password/reset/confirm/ with {uid, token, password}."""

    permission_classes = [AllowAny]

    def post(self, request):
        user = _user_from_uid(request.data.get('uid', ''))
        token = request.data.get('token', '')
        password = request.data.get('password', '')
        if user is None or not default_token_generator.check_token(user, token):
            return Response({'detail': 'The link is wrong or expired.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            validate_password(password, user=user)
        except DjangoValidationError as error:
            return Response({'password': list(error.messages)}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            user.set_password(password)
            user.save(update_fields=['password'])
            _end_sessions(user)
        return Response({'detail': 'Password changed. Log in with the new password.'})


def _end_sessions(user):
    """Sessions opened with the old password end (access tokens live 15 minutes at most)."""
    for token in OutstandingToken.objects.filter(user=user, blacklistedtoken__isnull=True):
        BlacklistedToken.objects.get_or_create(token=token)


def _user_from_uid(uid):
    try:
        return User.objects.filter(pk=force_str(urlsafe_base64_decode(uid))).first()
    except (TypeError, ValueError, OverflowError):
        return None


class TelegramLinkView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/telegram/link/ — returns the bot link for a one-time code."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .telegram import create_link_code

        bot_username = getattr(settings, 'TELEGRAM_BOT_USERNAME', '')
        if not bot_username:
            return Response({'detail': 'The Telegram bot is not configured yet.'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        link = create_link_code(request.user)
        return Response({
            'url': f'https://t.me/{bot_username}?start={link.code}',
            'expires_at': link.expires_at,
        })


class CodeSerializer(serializers.Serializer):
    code = serializers.RegexField(r'^\d{6}$')


class TelegramVerifyView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/telegram/verify/ {code} — the code the bot sent after the contact was shared."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .telegram import verify_phone

        serializer = CodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not verify_phone(request.user, serializer.validated_data['code']):
            return Response({'detail': WRONG_CODE}, status=status.HTTP_400_BAD_REQUEST)
        return Response(user_summary(request.user))


class TelegramPasswordResetRequestView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/password/reset/telegram/ {phone}. Same answer whether the phone exists or not."""

    permission_classes = [AllowAny]

    def post(self, request):
        phone = normalize_phone(request.data.get('phone', ''))
        user = User.objects.filter(phone=phone, phone_verified=True, telegram_id__isnull=False).first() if phone else None
        if user is not None and not codes.recently_sent(user, 'password_reset'):
            try:
                send_code(user, 'password_reset')
            except DeliveryError:
                pass  # logged; the answer must not differ
        return Response({'detail': 'If this phone is verified, a code was sent to Telegram.'})


class TelegramPasswordResetConfirmView(AuthThrottleMixin, APIView):
    """POST /api/v1/auth/password/reset/telegram/confirm/ {phone, code, password}."""

    permission_classes = [AllowAny]

    def post(self, request):
        phone = normalize_phone(request.data.get('phone', ''))
        password = request.data.get('password', '')
        # Not only verified phones: a code from the bot proves the phone at this very moment.
        user = User.objects.filter(phone=phone, is_active=True).first() if phone else None
        # Checked for unknown phones too, so the answer does not tell which numbers are registered.
        try:
            validate_password(password, user=user)
        except DjangoValidationError as error:
            return Response({'password': list(error.messages)}, status=status.HTTP_400_BAD_REQUEST)
        row = codes.use_code(user, 'password_reset', request.data.get('code', '')) if user else None
        if row is None:
            return Response({'detail': WRONG_CODE}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            user.set_password(password)
            user.save(update_fields=['password'])
            email_unverified = row.telegram_id is not None and apply_bot_reset(user, row.telegram_id)
            _end_sessions(user)
        return Response({'detail': 'Password changed. Log in with the new password.',
                         'email_unverified': email_unverified})
