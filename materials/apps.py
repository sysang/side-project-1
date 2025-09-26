from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class MaterialsAppConfig(AppConfig):
    name = 'materials'
    label = 'materials'
    verbose_name = _("Materials")
