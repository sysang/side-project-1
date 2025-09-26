from django.apps import AppConfig
from django.db.models.signals import post_save
from django.utils.translation import ugettext_lazy as _

from .handlers import on_material_post_save
from .handlers import on_article_post_create


class ArticlesConfig(AppConfig):
    name = 'articles'
    label = 'articles'
    verbose_name = _('articles')

    def ready(self):
        post_save.connect(on_material_post_save, sender='materials.Material')
        post_save.connect(on_article_post_create, sender='articles.Article')
