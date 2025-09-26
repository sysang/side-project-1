from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.search.queryset import SearchableQuerySetMixin
from wagtail.documents.models import AbstractDocument
from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList

import docx

class MaterialQuerySet(SearchableQuerySetMixin, models.QuerySet):
    pass


class Material(AbstractDocument):
    # overide parent
    file = models.FileField(upload_to='documents', verbose_name=_('file'))
    keybert_keywords = models.TextField(null=True, verbose_name=_('keyBert keywords'))
    textrank_keywords = models.TextField(null=True, verbose_name=_('TextRank keywords'))
    yake_keywords = models.TextField(null=True, verbose_name=_('Yake keywords'))

    is_read = models.BooleanField(
            default=False,
            verbose_name=_('is read'),
    )

    excerpt = models.TextField(
            null=True,
            blank=True,
            max_length=500,
            verbose_name=_('excerpt'),
    )

    custom_panels = [
        MultiFieldPanel([
            FieldPanel('title', classname='ml-title',),
            FieldPanel('tags', classname='ml-tags',),
            FieldPanel('excerpt', classname='ml-excerpt',)
        ])
    ]
    edit_handler = ObjectList(custom_panels)

    admin_form_fields = (
        'title',
        'file',
        'excerpt',
        'tags',
    )

    class Meta:
        verbose_name = _('material')
        verbose_name_plural = _('materials')

    def set_excerpt(self):
        doc = docx.Document(self.file)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
            data = '\n'.join(full_text)

            if len(data) > 500:
                full_text.pop()
                data = '\n'.join(full_text)
                break

        self.excerpt = data

    def set_read(self):
        self.is_read = True

    def get_paragraphs(self):
        doc = docx.Document(self.file)
        paragraphs = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                paragraphs.append(para.text)

        return paragraphs

    def extract_keywords(self):
        from keywords_extraction import Algorithms
        algorithms = Algorithms.getInstance(language='nl')

        paragraphs = self.get_paragraphs()
        text = '\n'.join(paragraphs)

        yake_keywords = [k[0] for k in algorithms.yake_impl(text)]
        keybert_keywords = [k[0] for k in algorithms.keybert_impl(text)]
        textrank_keywords = [k[0] for k in algorithms.textrank_impl(text)]

        self.yake_keywords = '|'.join(yake_keywords)
        self.keybert_keywords = '|'.join(keybert_keywords)
        self.textrank_keywords = '|'.join(textrank_keywords)

        self.save(update_fields=['yake_keywords', 'keybert_keywords', 'textrank_keywords'])

    @staticmethod
    def import_all_materials():
        materials = Material.objects.filter(is_read__exact=False)

        for record in materials:
            record.extract_keywords()

