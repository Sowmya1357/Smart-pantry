"""ASGI config for Smart Pantry."""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smart_pantry.settings")
application = get_asgi_application()
