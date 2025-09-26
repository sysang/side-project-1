from django.db import models
from django_jsonform.models.fields import ArrayField

from wagtail.contrib.settings.models import register_setting, BaseSetting
from wagtailschemaorg.models import BaseLDSetting
from wagtailschemaorg.registry import register_site_thing


@register_setting
@register_site_thing
class LinkBuildingKeyword(BaseLDSetting):
  keywords = ArrayField(
        models.CharField(max_length=32, blank=True, null=True),
        null=True,
      )

