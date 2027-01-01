"""Settings for the live server."""

from .base import *
from .base import env

# Only answer requests sent to our own domain
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")

# Nginx handles HTTPS and tells Django about it through this header
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Send every HTTP request to HTTPS
SECURE_SSL_REDIRECT = True

# Send cookies over HTTPS only
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Browsers remember to use HTTPS for one hour; raise this once the site is stable
SECURE_HSTS_SECONDS = 3600
