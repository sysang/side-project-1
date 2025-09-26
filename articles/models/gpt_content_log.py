import traceback
from typing import List
from pydantic import validate_arguments

from django.db import models
from django.utils.translation import gettext_lazy as _

class GptContentLog(models.Model):
    block_id = models.CharField(max_length=255, verbose_name=_('reference id'))
    page_id = models.IntegerField(verbose_name=_('page id'));
    template_id = models.IntegerField(verbose_name=_('template id'));
    prompts_json = models.TextField(verbose_name=_('prompts'),)
    variables_json = models.TextField(verbose_name=_('prompt templates variables'),)
    parameters_json = models.TextField(
        null=True,
        verbose_name=_('generative sampling parametes'),
    )
    result_json = models.TextField(
        default='',
        null=True,
        verbose_name=_('result'),
    )
    error = models.TextField(
        default='',
        null=True,
        verbose_name=_('error'),
    )
    is_finished = models.BooleanField(default=False, null=False, verbose_name=_('is finished'))
    is_applied = models.BooleanField(default=False, null=False, verbose_name=_('is applied'))
    is_rendered = models.BooleanField(default=False, null=False, verbose_name=_('is rendered'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))
