"""
ASGI config for MusicApp project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/asgi/
"""

from django.urls import re_path
from django.urls import path
#from . import consumers 
from core.consumers import VideoConsumer  # Import from the core app


websocket_urlpatterns = [
    path('ws/posture_video/', VideoConsumer.as_asgi()),
    #re_path(r'ws/posture_video/$', VideoConsumer.as_asgi()),
    #path('ws/posture_video/', consumers.VideoConsumer.as_asgi()), 
]

#import os
#from django.core.asgi import get_asgi_application
#os.environ.setdefault("DJANGO_SETTINGS_MODULE", "MusicApp.settings")
#application = get_asgi_application()
