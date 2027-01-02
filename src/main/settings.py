"""
Django settings for Barvala-Baval-Parivar-Backend (main project config).
"""

import importlib.util
from pathlib import Path

from corsheaders.defaults import default_headers
import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, True),
)
environ.Env.read_env(BASE_DIR.parent.parent / ".env")

SECRET_KEY = env("SECRET_KEY", default="django-insecure-change-me-in-prod")

DEBUG = env("DEBUG")

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["*"] if DEBUG else [])

CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Application definition

DJANGO_APPS = [
    "main.apps.MongoAdminConfig",
    "main.apps.MongoAuthConfig",
    "main.apps.MongoContentTypesConfig",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "django_mongodb_backend",
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    "drf_spectacular",
]

LOCAL_APPS = [
    "apps.users",
    "apps.geography",
    "apps.members",
    "apps.business",
    "apps.events",
    "apps.gallery",
    "apps.results",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "main.middlewares.RequestLoggingMiddleware",
    "main.middlewares.LanguageMiddleware",
]

if importlib.util.find_spec("whitenoise"):
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "main.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "main.wsgi.application"
ASGI_APPLICATION = "main.asgi.application"


# Database

import sys
TESTING = "test" in sys.argv or "pytest" in sys.modules

if TESTING:
    DATABASES = {
        "default": {
            "ENGINE": "django_mongodb_backend",
            "HOST": env("MONGODB_URI", default="mongodb://localhost:27017"),
            "NAME": env("MONGODB_TEST_DB", default="barvala_baval_parivar_test"),
            "TEST": {
                "NAME": env("MONGODB_TEST_DB", default="barvala_baval_parivar_test"),
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django_mongodb_backend",
            "HOST": env("MONGODB_URI", default="mongodb://localhost:27017"),
            "NAME": env("MONGODB_DB", default="barvala_baval_parivar"),
        }
    }

MIGRATION_MODULES = {
    "admin": "mongo_migrations.admin",
    "auth": "mongo_migrations.auth",
    "contenttypes": "mongo_migrations.contenttypes",
}


# Cache

REDIS_URL = env("REDIS_URL", default="")
if TESTING or not REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
        }
    }



# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internationalization

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# Static & media files

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

if importlib.util.find_spec("whitenoise"):
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
        },
    }

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
BASE_URL = env("BASE_URL", default="")

DEFAULT_AUTO_FIELD = "django_mongodb_backend.fields.ObjectIdAutoField"

AUTH_USER_MODEL = "users.User"


# Django REST Framework

REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "main.pagination.DefaultPagination",
    "PAGE_SIZE": 20,
    "EXCEPTION_HANDLER": "main.exceptions.custom_exception_handler",
    "DEFAULT_RENDERER_CLASSES": [
        "main.renderers.MongoJSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "login": "10/min",
        "otp": "5/min",
        "onesignal": "10/min",
    },
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Barvala-Baval-Parivar-Backend API",
    "DESCRIPTION": "Community platform backend — members, business directory, events, galleries, results.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "DISABLE_ERRORS_AND_WARNINGS": True,
}


# Celery

CELERY_BROKER_URL = env("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default="redis://localhost:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE


# JWT (custom member auth — apps.members.authentication.MemberJWTAuthentication,
# tokens are issued for MemberEnglish/MemberGujarati rows, not AUTH_USER_MODEL)

MEMBER_JWT_EXPIRY_DAYS = env.int("MEMBER_JWT_EXPIRY_DAYS", default=1000)

DEFAULT_SURNAME_EN = env("DEFAULT_SURNAME_EN", default="")
DEFAULT_SURNAME_GU = env("DEFAULT_SURNAME_GU", default="")
ALLOWED_VILLAGE_NAME = env("ALLOWED_VILLAGE_NAME", default="").strip()


# Email (OTP delivery)

EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend",
)
EMAIL_HOST = env("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default=EMAIL_HOST_USER or "webmaster@localhost")
SUPPORT_EMAIL = env("SUPPORT_EMAIL", default="")


# OneSignal push notifications — deferred, unset until real credentials exist.
# apps.members/apps.events call helpers.notifications.send_notification, which
# no-ops (logs only) while these are blank.

ONESIGNAL_APP_ID = env("ONESIGNAL_APP_ID", default="")
ONESIGNAL_API_KEY = env("ONESIGNAL_API_KEY", default="")


# Google Drive sync — deferred, unset until real credentials exist.
# apps.gallery.services falls back to a no-op sync while these are blank.

GOOGLE_DRIVE_CREDENTIALS_FILE = env("GOOGLE_DRIVE_CREDENTIALS_FILE", default="")
GOOGLE_DRIVE_TOKEN_FILE = env("GOOGLE_DRIVE_TOKEN_FILE", default="")


# CORS (Flutter Web / browser clients)

CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=not bool(CORS_ALLOWED_ORIGINS))
CORS_ALLOW_HEADERS = [
    *default_headers,
    "accept-language",
    "versioncode",
    "devicetype",
    "idempotency-key",
]
