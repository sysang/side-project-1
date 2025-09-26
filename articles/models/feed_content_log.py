import traceback
from typing import List
from pydantic import validate_arguments

from django.db import models
from django.utils.translation import gettext_lazy as _

class FeedContentLog(models.Model):
    file = models.CharField(max_length=255, null=False, verbose_name=_('file'))
    type = models.CharField(max_length=255, default='topic', null=False, verbose_name=_('file'))
    is_finished = models.BooleanField(default=False, null=False, verbose_name=_('is_finished'))
    is_error = models.BooleanField(default=False, null=False, verbose_name=_('is_error'))
    info = models.TextField(null=True, verbose_name=_('text'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))

    @validate_arguments
    def set_error(self, error, url, result: List):
      info = {
            'error': error,
            'traceback': traceback.extract_tb(error.__traceback__),
            'at_url': url,
            'done_ids': result,
          }

      self.info = str(info)
      self.is_error = True

    @validate_arguments
    def set_finished(self, result: List):

      info = {
            'ids': result
          }

      self.info = str(info)
      self.is_finished = True

    @classmethod
    def is_file_digested(self, file):
      return FeedContentLog.objects.filter(file=file, is_finished=True).exists()

