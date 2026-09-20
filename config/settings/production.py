"""Production overrides — see docs/DEPLOYMENT.md.

Must set: DEBUG=False, explicit ALLOWED_HOSTS, SECURE_SSL_REDIRECT=True,
SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True,
SECURE_HSTS_SECONDS, SECURE_CONTENT_TYPE_NOSNIFF, X_FRAME_OPTIONS='DENY',
CSRF_TRUSTED_ORIGINS from env, static files served via whitenoise.

TODO: implement. from .base import *  # noqa
"""
