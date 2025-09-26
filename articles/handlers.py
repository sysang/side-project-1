from .dbfunctions import split_material_to_paragraphs


def on_material_post_save(**kwargs):
    update_fields = kwargs.get('update_fields', [])
    instance = kwargs.get('instance', None)

    if (
            instance
            and not instance.is_read
            and update_fields
            and 'yake_keywords' in update_fields
            and 'keybert_keywords' in update_fields
            and 'textrank_keywords' in update_fields):

        split_material_to_paragraphs(instance)


def on_article_post_create(**kwargs):

  from articles.models import LinkEntity

  created = kwargs.get('created', None)

  if created:
    article = kwargs.get('instance', None)
    LinkEntity.derive_from_article(article=article)
