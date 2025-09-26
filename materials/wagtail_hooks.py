from django.urls import include, path

from wagtail.core import hooks

from . import admin_urls


# This is to intergrate django admin module
# For integratiing wagtail model admin module check admin.py
@hooks.register('register_admin_urls')
def register_admin_urls():
    return [
        path('materials/', include(admin_urls, namespace='materials')),
    ]
