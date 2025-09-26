import sys

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from keywords_extraction import Algorithms

from articles.models import Article, LinkEntity, LinkReference, DitaTopic

LANGUAGE = settings.NLP_LANGUAGE

class Command(BaseCommand):

  def handle(self, *args, **options):
    articles = get_articles()
    print('articles: ', articles)

    for article in articles:
      nounphrases = extract_nounphrases_from_text(text=article.body)
      print('nounphrases: ', nounphrases)
      link_entities = get_link_entities_by_text(nounphrases, article=article)
      print('link_entities: ', [lken.id for lken in link_entities])

      data = []
      for lken in link_entities:

        # IMPORTANT: Do not refer to itself
        if article.id == lken.article.id:
            print('Self reference, ignore!')
            continue

        ref = LinkReference(
              article=article,
              linkentity=lken,
            )
        data.append(ref)

      LinkReference.objects.bulk_create(data)

      article.link_building = True
      article.save()

def get_articles():
  return Article.objects.filter(link_building=False).all()

def extract_nounphrases_from_text(text):
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  keybert_top_n = 11
  textrank_top_n = 7

  keybert_keywords = algorithms.keybert_impl(text, top_n=keybert_top_n)
  textrank_keyworks = algorithms.textrank_impl(text, top_n=textrank_top_n)

  nounphrases = keybert_keywords + []
  for kw in textrank_keyworks:
    if kw not in nounphrases:
      nounphrases.append(kw)

  result = []
  for kw, score in nounphrases:
    result.append(kw)

  return result

def get_link_entities_by_text(nounphrases, article):
  article_topics = article.get_createdwork_topics()

  linkentities = []
  for nounphrase in nounphrases:
    items = LinkEntity.objects.filter(text=nounphrase).exclude(article_id__exact=article.id).all()

    if len(items) == 0:
      continue

    if len(items) == 1:
      linkentities.append(items[0])
      continue

    # TODO: improve the logic instead of arbitarily chooose first one
    if len(article_topics) == 0:
      linkentities.append(items[0])
      continue

    item = decide_linkentity_by_similarity(linkentities=items, article_topics=article_topics)
    linkentities.append(item)

  return linkentities

def decide_linkentity_by_similarity(linkentities, article_topics):
  print('[INFO] Decide best linkentity between: ', linkentities)
  print('[INFO] article_topics: ', article_topics)
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  THRESHOLD = 0.51

  score_table = []

  for linkentity in linkentities:
    related_topics = linkentity.article.get_createdwork_topics()
    scores = 0
    print('[INFO] linkentity: ', linkentity.id, ' ;related_topics', related_topics)

    for reltop in related_topics:
      doc1 = algorithms.spacy_nlp(reltop)

      for topic in article_topics:
        doc2 = algorithms.spacy_nlp(topic)
        score = doc2.similarity(doc1)
        if score > THRESHOLD:
          scores += score

    score_table.append((scores, linkentity))

  print('score_table: ', score_table)
  rank_table = sorted(score_table, key=lambda record: record[0], reverse=True)
  print('rank_table: ', rank_table)
  score, linkentity = rank_table[0]

  print('result: ', linkentity.id)

  return linkentity



