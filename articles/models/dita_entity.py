import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList
from wagtail.api import APIField


class DitaEntity(models.Model):
    text = models.CharField(max_length=255, null=False, verbose_name=_('text'))
    doc_uuid = models.UUIDField(null=False, verbose_name=_('document uuid'), editable=False)
    from_url = models.CharField(max_length=255, null=False, verbose_name=_('from url'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))

    @classmethod
    def is_page_digested(self, url):
      return DitaEntity.objects.filter(from_url=url).exists()
