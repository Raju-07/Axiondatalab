"""Production settings for Axion Data Lab (VPS and Render Free Web Service)."""
import os

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401, F403
from .base import BASE_DIR, SECRET_KEY, env_bool, env_list

DEBUG = env_bool("DEBUG", False)

if not SECRET_KEY or SECRET_KEY.startswith("replace-with-"):
    raise ImproperlyConfigured(
        "SECRET_KEY environment variable must be set to a secure value in production."
    )

# Hosts: include local, Render wildcard, any env values, and dynamic Render hostname
ALLOWED_HOSTS = list(
    dict.fromkeys(
        [
            "127.0.0.1",
            "localhost",
            ".onrender.com",
            *env_list("ALLOWED_HOSTS", ""),
        ]
    )
)
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "").strip()
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# CSRF Trusted Origins: include Render wildcard, env values, and dynamic Render URL
CSRF_TRUSTED_ORIGINS = list(
    dict.fromkeys(
        [
            "https://*.onrender.com",
            *env_list("CSRF_TRUSTED_ORIGINS", ""),
        ]
    )
)
if RENDER_EXTERNAL_HOSTNAME:
    render_origin = f"https://{RENDER_EXTERNAL_HOSTNAME}"
    if render_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(render_origin)

# Database: use DATABASE_URL (PostgreSQL on Render/VPS) with automatic SQLite fallback
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        conn_health_checks=True,
    )
}

# Static files: WhiteNoise compressed storage without strict manifest crashes
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}
WHITENOISE_MAX_AGE = 31536000

# Proxy / HTTPS Configuration (Render / Nginx / Cloudflare)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

# Render sets RENDER=true and handles HTTP->HTTPS redirection at the edge.
_default_ssl_redirect = not env_bool("RENDER", False)
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", _default_ssl_redirect)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# HTTP Strict Transport Security (1 year)
SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Security Headers
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
