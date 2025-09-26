from typing import List

from django.db import models
from django.utils.translation import gettext_lazy as _

from .dita_topic import DitaTopic


class CreatedWorkConfiguration(models.Model):
    class Type(models.TextChoices):
        SEARCHING = ('SCH', 'searching')
        THEMING = ('THM', 'theming')

    key = models.CharField(max_length=255, unique=False, null=False, verbose_name=_('key'))
    type = models.CharField(max_length=3, choices=Type.choices, null=False, verbose_name=_('type'))

class CreatedWork(models.Model):
    by_configurations = models.ManyToManyField(
          CreatedWorkConfiguration,
          verbose_name=_('By Configuration'),
          help_text=_('searching keys or theming keys that lead to the choice of topic ids.')
        )
    choices = models.ManyToManyField(DitaTopic, verbose_name=_('main topics'))
    prime_topics = models.CharField(max_length=255, null=False, default='', verbose_name=_('prime topics'))
    topics = models.CharField(max_length=255, null=False, verbose_name=_('topcis that are used to build body text'))
    body = models.TextField(null=False, verbose_name=_('body text'))
    is_used = models.BooleanField(default=True, null=False, verbose_name=_('is used'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))

    def set_topics(self, data: List):
      list_of_str = [ str(item) for item in data ]
      value = ';'.join(list_of_str)
      self.topics = value

    def get_topics(self):
      data = self.topics.split(';')

      return [int(item) for item in data ]

    def get_prime_topics(self):
      data = self.prime_topics.split(';')

      return [int(item) for item in data ]
