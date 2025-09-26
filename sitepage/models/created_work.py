from django.db import models
from django.utils.translation import gettext_lazy as _

from articles.models import CreatedWork, ImageSemanticLink


class SitePageCreatedWork(models.Model):
  sitepage = models.ForeignKey(
        'sitepage.SitePage',
        related_name='createdworks',
        related_query_name='createdwork',
        null=False,
        on_delete=models.CASCADE,
        verbose_name=_('Sitepage'),
      )
  createdwork = models.ForeignKey(
        CreatedWork,
        null=False,
        on_delete=models.PROTECT,
        verbose_name=_('Created work')
      )
  imagesemanticlink = models.ManyToManyField(
        ImageSemanticLink,
        verbose_name=_('Medium block images'),
      )
  streamblock_id = models.UUIDField(unique=True, null=False, editable=False, verbose_name=_('Streamblock uuid'))

  @classmethod
  def bulk_create(cls, data):
    instances = []
    for item in data:
      ins = SitePageCreatedWork(
          sitepage_id=item['sitepage_id'],
          createdwork_id=item['createdwork_id'],
          streamblock_id=item['streamblock_id'],
          )
      instances.append(ins)

    return SitePageCreatedWork.objects.bulk_create(instances)
