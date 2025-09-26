import hashlib

from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList
from wagtail.api import APIField

# from keywords_extraction import Algorithms


CONTEXT_OF_KEYPHRASE = [
            ('local', 'local'),
            ('global', 'global'),
        ]

HASH_SALT = b'd43e1a36b1f'


class Paragraph(models.Model):
    text = models.TextField(verbose_name=_('text'))
    keywords = models.TextField(null=True, verbose_name=_('keywords'))
    orig_material_file = models.CharField(max_length=255, null=True, db_index=True, verbose_name=_('original material file'))
    orig_material_id = models.IntegerField(db_index=True, null=True, verbose_name=_('original material id'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))

    custom_panels = [
        MultiFieldPanel([
            FieldPanel('text', classname='pa-text',),
            FieldPanel('keywords', classname='pa-text',),
        ])
    ]
    edit_handler = ObjectList(custom_panels)

    api_fields = [
        APIField('text'),
        APIField('keywords'),
    ]

    def save(self, *args, **kwargs):
        # if not self.keywords:
        #     self.keywords = Paragraph.extract_keywords(self.text)

        super().save(*args, **kwargs)

        keyword_list = Paragraph.split_keywords(self.keywords)
        Keyword.insert_keywords(keyword_list, self)

    # @classmethod
    # def extract_keywords(self, text):
    #     algorithms = Algorithms.getInstance(language='nl')
    #     keywords = [k[0] for k in algorithms.keybert_impl(text, top_n=3)]

    #     return '|'.join(keywords)

    @classmethod
    def split_keywords(self, text: str):
        return text.split('|')


class Keyword(models.Model):
    text = models.TextField(db_index=True, verbose_name=_('text'),)
    hashed = models.BigIntegerField(db_index=True, verbose_name=_('Integer hash'),)
    context = models.CharField(choices=CONTEXT_OF_KEYPHRASE, max_length=32, verbose_name=_('context'))
    relevance_of = models.ForeignKey(
            Paragraph,
            on_delete=models.CASCADE,
            related_name='keyphrases',  # Consult https://docs.djangoproject.com/en/3.1/topics/db/queries/#one-to-many-relationships
            verbose_name=_('relevance of')
            )

    api_fields = [
        APIField('text'),
    ]

    @classmethod
    def insert_keywords(self, keyword_list: list, paragraph):
        keyword_raw_data = []
        for k in keyword_list:
            keyword_raw_data.append(Keyword(
                    text=k,
                    hashed=Keyword.hash_text(k),
                    context='local',
                    relevance_of=paragraph
                ))

        Keyword.objects.bulk_create(keyword_raw_data)

    @classmethod
    def hash_text(self, text):
        h = hashlib.blake2b(key=HASH_SALT, digest_size=16)
        h.update(text.encode("utf-8"))
        return int(h.hexdigest(), 16) % (10 ** 14)
