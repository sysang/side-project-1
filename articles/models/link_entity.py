from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList

from .dita_topic import DitaTopic


class LinkEntity(models.Model):
  article = models.ForeignKey(
        'articles.Article',
        on_delete=models.CASCADE,
        related_name='linkentities',
        blank=False,
        null=False,
        verbose_name=_('article')
      )
  text = models.CharField(max_length=255, unique=False, null=False, verbose_name=_('text'))

  custom_panels = [
      MultiFieldPanel([
          FieldPanel('article', classname='aritcle'),
          FieldPanel('text', classname='text'),
      ])
  ]
  edit_handler = ObjectList(custom_panels)

  class Meta:
    constraints = [
          models.UniqueConstraint(fields=['text', 'article_id'], name='unique_article_referene')
        ]

  @classmethod
  def derive_from_article(self, article):
    if not article.createdwork:
      return None

    topic_ids = article.createdwork.get_prime_topics()
    topics = DitaTopic.objects.filter(id__in=topic_ids).all()
    topics = { top.topic:top for top in topics }

    data = []
    for top in topics.values():
      linkentity = LinkEntity(
            article=article,
            text=top.topic,
          )
      data.append(linkentity)

    LinkEntity.objects.bulk_create(data)


class LinkReference(models.Model):
  article = models.ForeignKey(
        'articles.Article',
        on_delete=models.CASCADE,
        related_name='references',
        blank=False,
        null=False,
        verbose_name=_('article')
      )
  linkentity = models.ForeignKey(
        LinkEntity,
        on_delete=models.CASCADE,
        related_name='referred',
        blank=False,
        null=False,
        verbose_name=_('link entity')
      )
