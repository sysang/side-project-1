from hashlib import blake2b

from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.api import APIField

from wagtail.images.models import Image
from wagtail.images.api.fields import ImageRenditionField


class CustomImage(Image):
    @property
    def thumbnail_url(self):
        return self.get_rendition('width-150').url

    api_fields = [
        APIField('thumbnail_url'),
        APIField('tags')
    ]

class ImageSemanticLink(models.Model):
  orig_caption1 = models.TextField(null=False, verbose_name=_('original caption1'))
  orig_caption2 = models.TextField(null=False, verbose_name=_('original caption2'))
  caption1 = models.TextField(null=False, verbose_name=_('caption1'))
  caption2 = models.TextField(null=False, verbose_name=_('caption2'))
  hashed_caption1 = models.CharField(max_length=255, unique=True, null=False, verbose_name=_('hashed caption 1'))
  hashed_caption2 = models.CharField(max_length=255, unique=True, null=False, verbose_name=_('hashed caption 2'))
  hashed_uri = models.CharField(max_length=255, unique=True, null=False, verbose_name=_('hashed uri'))
  image = models.ForeignKey(CustomImage, on_delete=models.PROTECT, verbose_name=_('image'))

  def blake2b_hash(self, text):
    return blake2b(text.encode(encoding='utf-8')).hexdigest()

  def set_hashed_caption1(self, text):
    self.hashed_caption1 = self.blake2b_hash(text)

  def set_hashed_caption2(self, text):
    self.hashed_caption2 = self.blake2b_hash(text)

  def exists(self):
    return ImageSemanticLink.objects.filter(hashed_caption1=self.hashed_caption1).exists() or ImageSemanticLink.objects.filter(hashed_caption2=self.hashed_caption2).exists()



