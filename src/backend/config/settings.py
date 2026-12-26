"""
Django settings for the mall project (backend: API + admin).

Secrets and environment-specific values come from src/backend/.env
(see .env.example in the repo root). Never write a secret in this file.

The backend runs in Docker in every environment (see docker-compose.yml).
The React frontend is served from another origin (Netlify), so CORS is set here.

Docs: https://docs.djangoproject.com/en/5.2/ref/settings/
"""

import os
from pathlib import Path

from celery.schedules import crontab
from dotenv import load_dotenv

from config.redis_url import redis_url

BASE_DIR = Path(__file__).resolve().parent.parent  # src/backend/
REPO_DIR = BASE_DIR.parent.parent                   # repository root (in Docker: /app)

# Load src/backend/.env if it exists. Real environment variables win over the file.
load_dotenv(BASE_DIR / '.env')


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ('1', 'true', 'yes', 'on')


def env_on_unless_zero(name):
    """For security switches: only an explicit 0 turns them off, an empty value does not."""
    return os.environ.get(name, '').strip() != '0'


def env_required(name):
    value = os.environ.get(name, '').strip()
    if not value:
        raise RuntimeError(
            f'Missing environment variable {name}. Copy .env.example to src/backend/.env and fill it in.'
        )
    return value


def env_list(name):
    """Comma-separated list from the environment. Empty when the variable is not set."""
    return [item.strip() for item in os.environ.get(name, '').split(',') if item.strip()]


# The app version comes from the one VERSION file at the repo root (single source of truth).
APP_VERSION = (REPO_DIR / 'VERSION').read_text(encoding='utf-8').strip()

SECRET_KEY = env_required('DJANGO_SECRET_KEY')

DEBUG = env_bool('DJANGO_DEBUG', default=False)

ALLOWED_HOSTS = env_list('DJANGO_ALLOWED_HOSTS')

# Netlify (frontend) origins allowed to call the API. Empty = no cross-origin calls (fail closed).
CORS_ALLOWED_ORIGINS = env_list('DJANGO_CORS_ALLOWED_ORIGINS')

# Login and the cart use the session cookie, so the browser must send cookies cross-origin.
CORS_ALLOW_CREDENTIALS = True

# Origins allowed to POST forms (admin login) when the site is reached over HTTPS.
CSRF_TRUSTED_ORIGINS = env_list('DJANGO_CSRF_TRUSTED_ORIGINS')


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'rest_framework_simplejwt.token_blacklist',
    'drf_spectacular',
    'drf_spectacular_sidecar',
    'django_otp',
    'django_otp.plugins.otp_totp',
    'core',
]

# Our own user model (core.User) with a role field. Must be set before the first
# migration that creates the users table; changing it later is very hard.
AUTH_USER_MODEL = 'core.User'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django_otp.middleware.OTPMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database: PostgreSQL only (2026-12-20 decision)

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env_required('POSTGRES_DB'),
        'USER': env_required('POSTGRES_USER'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD', ''),
        'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
        'PORT': os.environ.get('POSTGRES_PORT', '5432'),
    }
}


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# Internationalization
# Site languages (2026-12-22 decision): 4 languages, all mandatory for content.
# uz = Uzbek Latin (default), uz-cyrl = Uzbek Cyrillic, ru = Russian, en = English.
# Content fields: name_uz_lat, name_uz_cyr, name_ru, name_en (see docs/decisions.md).

LANGUAGE_CODE = 'uz'

LANGUAGES = [
    ('uz', 'O‘zbekcha (lotin)'),
    ('uz-cyrl', 'Ўзбекча (кирилл)'),
    ('ru', 'Русский'),
    ('en', 'English'),
]

LOCALE_PATHS = [BASE_DIR / 'locale']

TIME_ZONE = 'Asia/Tashkent'

USE_I18N = True

USE_TZ = True


# Static files

STATIC_URL = 'static/'

# collectstatic writes here; WhiteNoise serves it (the Django admin needs its CSS and JS).
STATIC_ROOT = BASE_DIR / 'staticfiles'

# HTTPS settings for production. Off in local development (DEBUG=1), so the local
# Docker stack on plain http keeps working. The reverse proxy (Caddy/Nginx) sends the
# X-Forwarded-Proto header; DJANGO_BEHIND_PROXY=1 tells Django to trust it.
if env_bool('DJANGO_BEHIND_PROXY', default=False):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = env_bool('DJANGO_SECURE_SSL_REDIRECT', default=False)
SECURE_HSTS_SECONDS = int(os.environ.get('DJANGO_HSTS_SECONDS', '0'))  # e.g. 31536000 after HTTPS works

# Login: phone + password for customers (core.auth_backends.PhoneBackend),
# username + password for the admin sites (Django's ModelBackend).
AUTHENTICATION_BACKENDS = [
    'core.auth_backends.PhoneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

# Second factor for the two admin sites: a 6-digit code from an authenticator app (core/admin_2fa.py).
# On unless DJANGO_ADMIN_2FA=0. The customer API is not affected.
ADMIN_2FA = env_on_unless_zero('DJANGO_ADMIN_2FA')
OTP_TOTP_ISSUER = 'Savdo markazi'  # the account name shown in the authenticator app
TEST_RUNNER = 'core.test_runner.TestRunner'

# Cookies cross-site: the React app (Netlify) and the API (DigitalOcean) are on different
# domains. In production the cookies must be Secure and SameSite=None (decisions, Stage 5).
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = 'None' if not DEBUG else 'Lax'
CSRF_COOKIE_SAMESITE = 'None' if not DEBUG else 'Lax'

# Email (verification and password reset). The console backend prints mails in development.
EMAIL_BACKEND = os.environ.get('DJANGO_EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
DEFAULT_FROM_EMAIL = os.environ.get('DJANGO_DEFAULT_FROM_EMAIL', 'no-reply@localhost')
# Used when EMAIL_BACKEND is django.core.mail.backends.smtp.EmailBackend. The password lives in .env only.
EMAIL_HOST = os.environ.get('DJANGO_EMAIL_HOST', 'localhost')
EMAIL_PORT = int(os.environ.get('DJANGO_EMAIL_PORT') or 587)
EMAIL_HOST_USER = os.environ.get('DJANGO_EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('DJANGO_EMAIL_HOST_PASSWORD', '')
EMAIL_USE_SSL = env_bool('DJANGO_EMAIL_USE_SSL', default=False)  # port 465
EMAIL_USE_TLS = env_bool('DJANGO_EMAIL_USE_TLS', default=not EMAIL_USE_SSL)  # STARTTLS, port 587
EMAIL_TIMEOUT = 10  # seconds: a dead mail server must not hang a request
# Telegram bot. The token itself is secret (TELEGRAM_BOT_TOKEN in .env, never in code).
# Used in https://t.me/<name> links, so a leading @ is removed.
TELEGRAM_BOT_USERNAME = os.environ.get('TELEGRAM_BOT_USERNAME', '').lstrip('@')
# The mall's Telegram channel (@name or -100...). The bot must be an admin of it. Empty = no posting.
TELEGRAM_CHANNEL_ID = os.environ.get('TELEGRAM_CHANNEL_ID', '')
# Where the React site lives, for links in emails.
FRONTEND_URL = os.environ.get('DJANGO_FRONTEND_URL', 'http://localhost:5173')

# Uploaded files (floor maps, photos, banners). In production they must be served by
# a web server or storage service; see docs/DEPLOY.md (Stage 7).
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Public API: paginated lists, JSON only.
REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    # JWT in the Authorization header (decisions 2026-12-22). Django admin sites keep their sessions.
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework_simplejwt.authentication.JWTAuthentication'],
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.AnonRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '300/min',  # every public call by one visitor
        'auth': '10/min',   # login, register, password reset (AGENTS.md §7)
        'comment': '5/min',  # writing, changing and deleting commentaries
    },
}

# OpenAPI: /api/v1/docs/ (Swagger UI), /api/v1/schema/ (the file). Public while developing,
# on a real server only for a logged-in Django staff user.
SPECTACULAR_SETTINGS = {
    'TITLE': 'Savdo markazi API',
    'DESCRIPTION': (
        'Savdo markazi portali: katalog, hisob, savat va buyurtma. Narxlar butun so‘mda.\n\n'
        'Kirish: `Authorization: Bearer <access>`; refresh token httpOnly cookie’da.'
    ),
    'VERSION': APP_VERSION,
    'SERVE_INCLUDE_SCHEMA': False,
    'SCHEMA_PATH_PREFIX': '/api/v1',
    'COMPONENT_SPLIT_REQUEST': True,
    'SERVE_PERMISSIONS': ['rest_framework.permissions.AllowAny' if DEBUG else 'rest_framework.permissions.IsAdminUser'],
    'SERVE_AUTHENTICATION': ['rest_framework.authentication.SessionAuthentication'],
    'SWAGGER_UI_DIST': 'SIDECAR',
    'SWAGGER_UI_FAVICON_HREF': 'SIDECAR',
    'ENUM_NAME_OVERRIDES': {
        'ItemKindEnum': 'core.models.Item.Kind',
        'PostKindEnum': 'core.models.InstagramPost.Kind',
    },
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# JWT for the API. The access token lives in the browser's memory (React); the refresh token
# lives in an httpOnly cookie that JavaScript cannot read. Each refresh gives a new refresh token,
# and the old one is blacklisted (ROTATE + BLACKLIST), so a stolen one stops working quickly.
from datetime import timedelta  # noqa: E402

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=14),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
}


# Celery + Redis: background jobs (decisions 2026-12-22). Redis is reachable only inside the
# Docker network (no published port) and always needs the password from .env.
CELERY_BROKER_URL = redis_url(
    os.environ.get('REDIS_HOST', 'localhost'),
    os.environ.get('REDIS_PORT', '6379'),
    os.environ.get('REDIS_PASSWORD', ''),
)
CELERY_TASK_IGNORE_RESULT = True  # no result store: a message is sent or it fails in the worker
CELERY_TASK_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']  # never accept pickle: it can run code from the queue
CELERY_TASK_ACKS_LATE = True  # a job is removed from the queue only after it finished
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
# A web request must not hang when Redis is down (the message stays in the database).
CELERY_BROKER_TRANSPORT_OPTIONS = {'socket_connect_timeout': 3}
# The sweeper: queues pending bot messages again (runs in the worker, see docker-compose.yml).
CELERY_BEAT_SCHEDULE = {
    'requeue-pending-notifications': {'task': 'core.tasks.requeue_pending', 'schedule': 60.0},
    'alert-failed-messages': {'task': 'core.tasks.alert_failed_messages', 'schedule': 600.0},
    'daily-report': {'task': 'core.tasks.daily_report', 'schedule': crontab(hour=9, minute=0)},  # Tashkent
}
CELERY_TIMEZONE = TIME_ZONE

