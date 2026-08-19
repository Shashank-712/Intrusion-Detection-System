"""
ASGI config for ids_project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""
import os

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application

import ids_app.routing

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'ids_project.settings'
)

application = ProtocolTypeRouter({

    'http': get_asgi_application(),

    'websocket': AuthMiddlewareStack(

        URLRouter(
            ids_app.routing.websocket_urlpatterns
        )
    ),
})