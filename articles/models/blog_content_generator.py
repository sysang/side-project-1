import os
import sys
import traceback

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db import transaction

from wagtail.admin.edit_handlers import MultiFieldPanel, FieldPanel, ObjectList

from .article import Category, Article
from .dita_topic import DitaTopic
from sitepage import validate_autocontent_keywords

if os.environ.get('APP_TYPE', None) == 'admin':
    from articles.services.composing import create_content, pick_photo

class BlogContentGenerator(models.Model):

  class StatusCode(models.TextChoices):
      PENDING = ('PENDING', 'PENDING')
      PROCESSING = ('PROCESSING', 'PROCESSING')
      FAIL = ('FAIL', 'FAIL')
      DONE = ('DONE', 'DONE')

  sitepage = models.ForeignKey(
        'sitepage.SitePage',
        related_name='blogcontentgenerators',
        related_query_name='blogcontentgenerator',
        null=False,
        on_delete=models.CASCADE,
        verbose_name=_('Sitepage'),
      )
  category = models.ForeignKey(
          Category,
          on_delete=models.PROTECT,
          db_index=True,
          blank=True,
          null=True,
          verbose_name=_('category')
          )
  content_keywords = models.CharField(
      max_length=255,
      null=False, verbose_name=_('content keywords'),
      validators=[validate_autocontent_keywords],
      )
  content_themewords = models.CharField(
      max_length=255,
      null=False,
      verbose_name=_('content themewords'),
      validators=[validate_autocontent_keywords],
      )
  quantity = models.PositiveSmallIntegerField(null=False, verbose_name=('quantity'))
  completion = models.PositiveSmallIntegerField(null=True, verbose_name=('completion'))
  status = models.CharField(default=StatusCode.PENDING, max_length=10, choices=StatusCode.choices, null=False, verbose_name=_('status code'))
  info = models.TextField(null=True, verbose_name=_('text'))

  custom_panels = [
      MultiFieldPanel([
          FieldPanel('sitepage', classname='sitepage'),
          FieldPanel('category', classname='category'),
          FieldPanel('content_keywords', classname='content_keywords'),
          FieldPanel('content_themewords', classname='content_themewords'),
          FieldPanel('quantity', classname='quantity'),
      ])
  ]
  edit_handler = ObjectList(custom_panels)

  def get_content_keywords(self):
      return [w.strip() for w in self.content_keywords.split(';')]

  def get_content_themewords(self):
      return [w.strip() for w in self.content_themewords.split(';')]

  def set_processing(self):
    self.status = self.StatusCode.PROCESSING

  def set_done(self):
    self.status = self.StatusCode.DONE

  def set_fail(self):
    self.status = self.StatusCode.FAIL

  def save_result(self, result):

    info = {
          'ids': result
        }

    self.info = str(info)

  def save_error_message(self, error):
    info = {
          'error': error,
          'traceback': traceback.extract_tb(error.__traceback__),
        }

    self.info = str(info)

  def execute(self):

    def synthesize_content(keywords, themewords, quantity):
      width = 3
      n_images = 1
      packages = []
      for idx in range(quantity):
        createdwork = create_content(searchkeys=keywords, themingkeys=themewords, width=width)

        if not createdwork:
          continue

        topic_ids = createdwork.get_topics()
        topics = DitaTopic.objects.filter(id__in=topic_ids).values_list('topic', flat=True)
        topics = list(topics)
        imagesemanticlink = pick_photo(searchkeys=topics, n_images=n_images)

        if len(imagesemanticlink) <= 0:
          createdwork.delete()
          continue

        image = imagesemanticlink[0].image

        packages.append((createdwork, image))

      return packages

    def create_article(title, createdwork, image, category):
      article = Article(
              title=title,
              body=createdwork.body,
              createdwork_id=createdwork.id,
          )

      if image:
          article.image_id = image.id

      if category:
          articlecategory_id = category.id,

      return article

    def assign_article_to_page(rootpage, article):
      print('[INFO] Assign article to sitepage: ', rootpage.id)
      rootpage.add_child(instance=article)

    def finalize_job(generator, result):
      print('[INFO] Finalize job.')
      generator.completion = len(result)
      generator.save_result(result)
      generator.set_done()
      generator.save()

    def handle_error(generator, error):
      tb = sys.exc_info()[2]
      error.with_traceback(tb)

      generator.set_fail()
      generator.save_error_message(error=error)
      generator.save()

    # executing
    sitepage = self.sitepage
    keywords = self.get_content_keywords()
    themewords = self.get_content_themewords()
    category = self.category
    quantity = self.quantity

    print('[INFO] Generating blog content, generator_id(schedule): ', self.id)
    print('[INFO] Content keywords: ', keywords)
    print('[INFO] Content themewords: ', themewords)
    print('[INFO] Generating quantity: ', quantity)

    try:
      with transaction.atomic():
        packages = synthesize_content(
              keywords=keywords,
              themewords=themewords,
              quantity=quantity,
            )

        result = []
        for createdwork, image in packages:

          if not createdwork or not image:
            continue

          article = create_article(
                title='untitled',
                createdwork=createdwork,
                image=image,
                category=category,
              )

          assign_article_to_page(rootpage=sitepage, article=article)
          article.save()
          result.append(article.id)

        print('[INFO] Newly created articles: ', result)
        finalize_job(generator=self, result=result)

    except Exception as e:
      handle_error(generator=self, error=e)
