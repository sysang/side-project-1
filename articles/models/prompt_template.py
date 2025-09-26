from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList


class PromptTemplate(models.Model):
    title = models.CharField(max_length=255, verbose_name=_('title'))
    prompt_for_headline = models.TextField(verbose_name=_('Prompt template for headline'))
    prompt_for_body = models.TextField(verbose_name=_('prompt template for body'))

    custom_panels = [
        MultiFieldPanel([
            FieldPanel('title', classname='tpl-title',),
            FieldPanel('prompt_for_headline', classname='prompt-headline',),
            FieldPanel('prompt_for_body', classname='prompt-body',),
        ])
    ]
    edit_handler = ObjectList(custom_panels)

    def __str__(self):
        return self.title

