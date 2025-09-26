from django.apps import AppConfig
from django.db.models.signals import post_delete
from django.utils.translation import gettext_lazy as _

from .handlers import on_sitpagecreatedwork_post_delete

APP_NAME = 'sitepage'
APP_LABEL = 'sitepage'
VERBOSE_NAME = _("Site Page")

class AppConfig(AppConfig):
    name = APP_NAME
    label = APP_LABEL
    verbose_name = VERBOSE_NAME

    def ready(self):
        post_delete.connect(on_sitpagecreatedwork_post_delete, sender='sitepage.SitePageCreatedWork')
