from hashlib import blake2b

from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList
from wagtail.api import APIField

from .dita_entity import DitaEntity

HASH_SALT = b'e8b10b688ec6e6426e2a666104c920c6'

class DitaTopic(models.Model):
    text = models.TextField(verbose_name=_('text'))
    topic = models.CharField(max_length=255, null=False, verbose_name=_('topic'))
    knowledge_relatedness = models.CharField(max_length=255, null=False, verbose_name=_('knowledge relatedness'))
    entity = models.ForeignKey(DitaEntity, on_delete=models.PROTECT, verbose_name=_('entity'))
    contexts = models.TextField(null=False, verbose_name=_('contexts'))
    topic_type = models.CharField(max_length=255, null=False, verbose_name=_('topic type'))
    hashed = models.CharField(max_length=128, null=False, verbose_name=_('hashed'))
    from_url = models.CharField(max_length=255, null=False, verbose_name=_('from url'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))

    def save(self, *args, **kwargs):
      self.hash_text()
      super().save(*args, **kwargs)

    def hash_text(self):
      text_bytes = self.text.encode(encoding='utf-8')
      self.hashed = blake2b(text_bytes).hexdigest()

    @classmethod
    def is_content_imported(self, hashed):
      return DitaTopic.objects.filter(hashed=hashed).exists()

    @classmethod
    def is_page_digested(self, url):
      return DitaTopic.objects.filter(from_url=url).exists()
