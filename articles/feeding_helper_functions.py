import re
import uuid
from typing import AnyStr, Callable

from django.db import transaction
from django.conf import settings

import spacy

from spacy.tokens.span import Span
from spacy.lang.en import stop_words
from spacy.lang.en.stop_words import STOP_WORDS

from keywords_extraction import Algorithms

from .models import DitaTopic
from .models import DitaEntity

SPACE_CHAR = settings.NLP_SPACE_CHAR
LANGUAGE = settings.NLP_LANGUAGE
SIMILAR_THRESHOLD = settings.NLP_SIMILAR_THRESHOLD

print('[INFO] NLP for language: ', LANGUAGE)

if 'nl' == LANGUAGE:
  from spacy.lang.nl.stop_words import STOP_WORDS
else:
  from spacy.lang.en.stop_words import STOP_WORDS

def rank_keywords(_keywords, _base_point):
  """Unit test"""

  total_score = sum([ score for k, score in _keywords])
  result = {}
  if not total_score:
    return result

  for k, score in _keywords:
    _k = k.strip()
    if _k:
      result[_k] = _base_point * (score / total_score)

  return result

def find_best_keyword(_keywords):
  """Unit test"""

  best_keyword = ''
  highest_point = 0
  for k, point in _keywords.items():
    if point > highest_point:
      highest_point =  point
      best_keyword = k
    elif point == highest_point and len(k) > len(best_keyword):
      # Here is the approximation that a longer phrase will have more information
      # But it is not correct in case phrase solely has long words
      highest_point =  point
      best_keyword = k

  return best_keyword, highest_point

def compute_similarity_using_spacy_algo(phrase1, phrase2):
  algorithms = Algorithms.getInstance(language=LANGUAGE)

  if not phrase1 or not phrase2:
    return 0.0

  doc1 = algorithms.spacy_nlp(phrase1)
  doc2 = algorithms.spacy_nlp(phrase2)

  return doc1.similarity(doc2)

def find_best_predicate(_keywords, _best_keyword):
  """Unit test"""

  _highest_point = _keywords[_best_keyword]
  best_candiate = ''
  tracking_point = 0
  for k, point in _keywords.items():
    if point > tracking_point and point < _highest_point:
        tracking_point =  point
        best_candiate = k

  return best_candiate, tracking_point

def pad_space_for_punctuation(_text):
  post_pattern = re.compile(r'(\w)([\.\,\:\;\?\!\'\"\)\]])\s')
  pre_pattern = re.compile(r'\s([\'\"\(\[])(\w)')

  def _post(matchobj):
    groups = matchobj.groups()
    return groups[0] + SPACE_CHAR + groups[1] + SPACE_CHAR

  def _pre(matchobj):
    groups = matchobj.groups()
    return SPACE_CHAR + groups[0] + SPACE_CHAR + groups[1]

  _tmp = post_pattern.sub(_post, _text)
  _tmp = pre_pattern.sub(_pre, _tmp)

  return _tmp

def preprocess_text(_text):
  padded = pad_space_for_punctuation(_text)
  sentences = padded.split('.')

  result = []
  for sentence in sentences:
    tokens = sentence.split(SPACE_CHAR)
    tmp = []
    for token in tokens:
      stripped = token.strip()
      if stripped:
        tmp.append(stripped)
    if len(tmp) > 0:
      tmp = SPACE_CHAR.join(tmp)
      result.append(tmp)

  return ' . '.join(result) + ' .'

def perform_keywords_extraction_algorithms(_text, _config={}):
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  keybert_top_n = _config.get('keybert_top_n', 10)
  textrank_top_n = _config.get('textrank_top_n', 5)
  yake_top_n = _config.get('yake_top_n', 3)

  keybert_point = 1.5  # keywords extracted keybert will make higher score
  keybert_keywords = algorithms.keybert_impl(_text, top_n=keybert_top_n)
  keybert_ranks = rank_keywords(_keywords=keybert_keywords, _base_point=keybert_point)

  textrank_point = 1.2
  textrank_keyworks = algorithms.textrank_impl(_text, top_n=textrank_top_n)
  textrank_ranks = rank_keywords(_keywords=textrank_keyworks, _base_point=textrank_point)

  yake_point = 1
  yake_keyworks = algorithms.yake_impl(_text, top_n=yake_top_n)
  yake_ranks = rank_keywords(_keywords=yake_keyworks, _base_point=yake_point)

  return {
      'keybert_ranks': keybert_ranks,
      'textrank_ranks': textrank_ranks,
      'yake_ranks': yake_ranks,
    }

def summarize_keyword_point(_keywords):
  """Unit test"""

  new_rank = {}
  names = _keywords.keys()

  for name in names:
    for k, point in (list(_keywords[name].items())):
      if new_rank.get(k):
        new_rank[k] += point
      else:
        new_rank[k] = point

  return new_rank

def accumulate_similar_keywords(_keywords, _similar_threshold, compute_similarity_fn: Callable):
  """Unit test"""

  accumulated = _keywords.copy()

  # merge and accumulate similar phrases
  _keys = list(accumulated.keys())
  for i in range(len(_keys) - 1):
    for j in range(i + 1, len(_keys)):
      key_i = _keys[i]
      key_j = _keys[j]
      similarity = compute_similarity_fn(key_i, key_j)
      if similarity > _similar_threshold:
        # - Here is the approximation that a longer phrase will have more information hence is kept,
        #   but it is not correct in case phrase solely has long words
        # - Check `accumulated[key_i] > 0` to avoid of case that: i -> j then next turn k -> i but the mechanism can only
        #   process one round forward (unable to process i -> j twice)
        if len(key_i) > len(key_j) and accumulated[key_i] > 0:
          accumulated[key_i] += accumulated[key_j]
          accumulated[key_j] = 0
        else:
          accumulated[key_j] += accumulated[key_i]
          accumulated[key_i] = 0

  filtered = {}
  # remove items which have no point
  for k, v in accumulated.items():
    if v:
      filtered[k] = v

  return filtered

def tostring_without_stopword(_chunk: Span):
    result = []
    for t in _chunk:
      if t.is_stop:
        continue
      result.append(t.text)

    return SPACE_CHAR.join(result)

def extract_noun_phrase(_text):
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  docs = algorithms.spacy_nlp(_text)
  phrases = []

  for chunk in docs.noun_chunks:
      phrases.append(chunk.text)

  return phrases

def is_stop_word(_word, _stopwords):
  return _word.lower() in _stopwords

def filter_stop_word(phrase):
  result = []
  for w in phrase.split():
    if not is_stop_word(w.lower(), STOP_WORDS):
      result.append(w)

  return SPACE_CHAR.join(result)

def find_entity_by_reoccurrence(_noun_phrases, _similar_threshold, compute_similarity_fn: Callable):
  """
  - Unit test
  - After getting keyword of paragraph, looking for its main entity (so called theme)
  - Entity of paragraph is the container of meaning, based on this meaning of keyword emerges out of paragraph.
  - Under shadow (instruction) of ontologies entities play as connecting points to
    make a discourse being coherent and having rich information
  - Entity and keyword can be the same
  """
  DICISION_THRESHOLD = 3

  accumulated = {}
  # init count for phrases
  for phrase in _noun_phrases:
    if accumulated.get(phrase):
      accumulated[phrase] += 1
    else:
      accumulated[phrase] = 1

  _keys = list(accumulated.keys())
  phrase_quanity = len(_keys)
  for i in range(phrase_quanity - 1):
    for j in range(i + 1, phrase_quanity):
      phrase_i = _keys[i]
      phrase_j = _keys[j]
      similarity = compute_similarity_fn(phrase_i, phrase_j)
      if similarity > _similar_threshold:
        # Prefer to collect the shortest phrase
        if len(phrase_i) <= len(phrase_j) and accumulated[phrase_i] > 0:
          accumulated[phrase_i] += accumulated[phrase_j]
          accumulated[phrase_j] = 0
        elif accumulated[phrase_j] > 0:
          accumulated[phrase_j] += accumulated[phrase_i]
          accumulated[phrase_i] = 0

  filtered = {}
  for k, v in accumulated.items():
    # remove items which have no point
    # remove items which are stop-word
    if v  and not is_stop_word(k, STOP_WORDS):
      filtered[k] = v

  entity = None
  if len(filtered.items()) > 0:
    entity = max(filtered, key=filtered.get)

    if filtered[entity] <= 1:
      entity = None

  return entity, filtered

def find_entity_by_similar_sentence(_text, keyword):
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  similar_sentence = algorithms.sbert_model.semantic_search_sentence(corpus=_text, query=keyword)
  docs = algorithms.spacy_nlp(similar_sentence)

  entity = None
  for chunk in docs.noun_chunks:
    if chunk.root.dep_ in ['nsubj', 'nsubjpass'] and not is_stop_word(chunk.text, STOP_WORDS):
      entity = chunk.text

  return entity

def extract_keywords_from_text(_text, _similar_threshold):
  keywords = perform_keywords_extraction_algorithms(_text)
  keywords = summarize_keyword_point(_keywords=keywords)
  keywords = accumulate_similar_keywords(
      _keywords=keywords,
      _similar_threshold=_similar_threshold,
      compute_similarity_fn=compute_similarity_using_spacy_algo,
    )

  return keywords

def process_paragraph(_text):
  _text = preprocess_text(_text)

  keywords = extract_keywords_from_text(
      _text=_text,
      _similar_threshold=SIMILAR_THRESHOLD,
    )

  if len(keywords.items()) == 0:

    return {
        'topic': None,
        'knowledge_relatedness': None,
        'entity': None,
      }

  best_keyword, highest_point = find_best_keyword(_keywords=keywords)

  best_predicate, _ = find_best_predicate(_keywords=keywords, _best_keyword=best_keyword)

  noun_phrases = extract_noun_phrase(_text=_text)
  entity, _ = find_entity_by_reoccurrence(
        _noun_phrases=noun_phrases,
        _similar_threshold=SIMILAR_THRESHOLD,
        compute_similarity_fn=compute_similarity_using_spacy_algo,
      )

  if not entity:
    entity = find_entity_by_similar_sentence(_text, best_keyword)

  semantic_data = {
      'topic': best_keyword.strip().lower() if best_keyword else None,
      'knowledge_relatedness': best_predicate.strip().lower() if best_predicate else None,
      'entity': entity.strip().lower() if entity else None,
    }

  return semantic_data

def save_dita_topic(content, url):
    doc_uuid = uuid.uuid4()
    context_keywords = perform_keywords_extraction_algorithms(
                _text=content,
                _config={'keybert_top_n': 5, 'textrank_top_n': 3, 'yake_top_n': 1}
            )

    contexts = []
    for keywords in context_keywords.values():
        for kw in keywords.keys():
            contexts.append(kw)
    contexts = ';'.join(contexts)

    saving_data = []
    topic_type = 'concept'
    paragraphs = content.splitlines()

    with transaction.atomic():
      for paragraph in paragraphs:
        if not paragraph.strip():
          continue

        semantic_data = process_paragraph(_text=paragraph)
        topic, knowledge_relatedness, entity = semantic_data.values()

        print('[INFO] paragraph: ', paragraph)
        print('[INFO] semantic_data: ', semantic_data)

        if not topic or not knowledge_relatedness or not entity:
          continue

        if len(topic) > 255 or len(knowledge_relatedness) > 255 or len(url) > 255:
          print('[DEBUG] Text is too long to be stored in db.')
          print(f'[DEBUG] (topic) {topic}; (knowledge_relatedness) {knowledge_relatedness}; (entity) {entity}')
          continue

        item = DitaTopic(
                    text=paragraph,
                    topic=topic,
                    knowledge_relatedness=knowledge_relatedness,
                    # entity=entity_obj,
                    topic_type=topic_type,
                    contexts=contexts,
                    from_url=url)
        item.hash_text()

        if DitaTopic.is_content_imported(item.hashed):
          continue

        entity_obj = DitaEntity(
              text=entity,
              doc_uuid=doc_uuid,
              from_url=url,
            )
        entity_obj.save()
        item.entity = entity_obj

        saving_data.append(item)

      result = DitaTopic.objects.bulk_create(saving_data)

      return result

def save_dita_entity(content, url):
    doc_uuid = uuid.uuid4()

    saving_data = []
    paragraphs = content.splitlines()

    with transaction.atomic():
      for paragraph in paragraphs:
        if not paragraph.strip():
          continue

        semantic_data = process_paragraph(_text=paragraph)
        topic, knowledge_relatedness, entity = semantic_data.values()

        print('[INFO] paragraph: ', paragraph)
        print('[INFO] semantic_data: ', semantic_data)

        if not topic or not knowledge_relatedness or not entity:
            continue

        if len(topic) > 255 or len(knowledge_relatedness) > 255 or len(url) > 255:
          print('[DEBUG] Text is too long to be stored in db.')
          print(f'[DEBUG] (topic) {topic}; (knowledge_relatedness) {knowledge_relatedness}; (entity) {entity}')
          continue

        entity_obj = DitaEntity(
              text=entity,
              doc_uuid=doc_uuid,
              from_url=url,
            )

        saving_data.append(entity_obj)

      result = DitaEntity.objects.bulk_create(saving_data)

      return result
