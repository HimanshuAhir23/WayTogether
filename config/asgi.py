"""ASGI config (reserved for future real-time features, e.g. chat over
websockets — see docs/FUTURE_SCOPE.md; not required for the MVP)."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
application = get_asgi_application()
