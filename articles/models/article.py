from django.db import models
from django.utils.translation import gettext_lazy as _

from wagtail.core.models import Page
from wagtail.core.fields import RichTextField
from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList
from wagtail.images.edit_handlers import ImageChooserPanel

from .paragraph import Paragraph
from .image import CustomImage
from .created_work import CreatedWork
from .link_entity import LinkEntity
from .dita_topic import DitaTopic

POSITION_CHOICES = [
    ('top', 'Top'),
    ('right', 'Right'),
    ('bottom', 'Bottom'),
    ('left', 'Left'),
]


class Category(models.Model):
    title = models.CharField(max_length=255, verbose_name=_('title'))
    desc = models.TextField(
            verbose_name=_('description'),
            null=True,
            blank=True,
        )

    custom_panels = [
        MultiFieldPanel([
            FieldPanel('title', classname='cat-title',),
            FieldPanel('desc', classname='cat-desc',),
        ])
    ]
    edit_handler = ObjectList(custom_panels)

    def __str__(self):
        return self.title


class Article(Page):
    image = models.ForeignKey(
            CustomImage,
            on_delete=models.PROTECT,
            related_name='articles',  # Consult https://docs.djangoproject.com/en/3.1/topics/db/queries/#one-to-many-relationships
            blank=True,
            null=True,
            verbose_name=_('image')
            )

    image_thumbpos = models.CharField(
        max_length=32,
        choices=POSITION_CHOICES,
        default='left',
        verbose_name=_('Thumbnail Position'),
        )

    category = models.ForeignKey(
            Category,
            on_delete=models.PROTECT,
            related_name='articles',  # Consult https://docs.djangoproject.com/en/3.1/topics/db/queries/#one-to-many-relationships
            db_index=True,
            blank=True,
            null=True,
            verbose_name=_('category')
            )
    body = RichTextField(
          null=False,
          verbose_name=_('article main content')
        )
    created_at = models.DateTimeField(verbose_name=_('created at'), auto_now_add=True)

    createdwork = models.ForeignKey(
          CreatedWork,
          null=True,
          blank=True,
          on_delete=models.SET_NULL,
          verbose_name=_('Created work')
        )

    # Masking purpose, to not let Django throw error when declare for list_filter to non-field property
    rootpage_filter = models.BooleanField(
            verbose_name=_('Rootpage Filter'),
            blank=True,
            default=1
        )

    link_building = models.BooleanField(default=False, null=False, verbose_name=_('link building'))

    is_creatable = True

    parent_page_types = ['sitepage.SitePage']

    content_panels = Page.content_panels + [
          ImageChooserPanel('image'),
          FieldPanel('category'),
          FieldPanel('body'),
        ]

    @property
    def processed_body_content(self):
      return self.process_references(self.body)

    def process_references(self, body):
      """
        Longer phrases whoose substructure is identical to shorter phrase, this leads to two problems:
        1) if longer phrases is replaced after shorter phrases the appropriate replacement wrongly happens.
        To solve this problem longer phrase have to be processed before short phrase.
        2) if longer phrase is replaced before shorter phrases the replacement happens twice (wrongly).
        The second placement will be made for text of anchor tag of first replacment. To sove this problem,
        in first step text of anchor tag is assigned as placeholder instead of true text.
      """
      references = self.references.all()
      linkentity_ids = [ reference.linkentity_id for reference in references]
      linkentites = LinkEntity.objects.filter(id__in=linkentity_ids).all()

      points = []
      for linkentity in linkentites:
        referred_url = linkentity.article.get_full_url()

        if not referred_url:
          continue

        linkentity_id = linkentity.id
        placeholder = f"<placeholder-{linkentity_id}>"
        tag_html = f'<a href="{referred_url}">{placeholder}</a>'
        point = {
              'replaced_text': linkentity.text,
              'placeholder': placeholder,
              'tag_html': tag_html,
            }
        points.append(point)

      points = sorted(points, key=lambda point: len(point['replaced_text']), reverse=True)

      _body = body
      for point in points:
        _body = _body.replace(point['replaced_text'], point['tag_html'])
      for point in points:
        _body = _body.replace(point['placeholder'], point['replaced_text'])

      return _body

    def get_paragraphs_display(self):
        body_text = ''
        for p in self.paragraphs.all():
            body_text = body_text + '<p>' + p.text + '</p>'

        return body_text.strip()

    def get_createdwork_topics(self):
      if self.createdwork:
        topic_ids = self.createdwork.get_topics()
        article_topics = DitaTopic.objects.filter(id__in=topic_ids).values_list('topic', flat=True)
        article_topics = list(article_topics)
      else:
        article_topics = []

      return article_topics

    def get_analytics_id(self, type='gtag_id'):
        return self.rootpage.get_analytics_id(type)

    @property
    def rootpage(self):
        return self.get_parent().specific

    def get_template(self, request):
        return self.get_parent().specific.thematic_template('article.html')

    @property
    def thematic_palette_to_css(self):
        return self.rootpage.thematic_palette_to_css

    def get_related(self, quantity):
        if not self.category:
            return []

        return Article.objects.descendant_of(self.rootpage).filter(category_id__exact=self.category.id).exclude(id__exact=self.id).order_by('-created_at')[:quantity]

    @property
    def related(self):
        return self.get_related(quantity=7)

    @property
    def related_4(self):
        return self.get_related(quantity=4)

    def thematic_template(self, template):
        return self.rootpage.thematic_template(template)


class ArticleParagraph(models.Model):
    paragraph = models.ForeignKey(Paragraph, on_delete=models.PROTECT,)
    article = models.ForeignKey(Article, db_index=True, on_delete=models.CASCADE,)
    order = models.IntegerField(verbose_name=_('order'))
