import random
from typing import List
from pydantic import validate_arguments
from hashlib import blake2b

from django.db import connection
from django.db.models import Q
from django.conf import settings

from sklearn.cluster import KMeans
import torch
import clip
from PIL import Image as PILImage
from sentence_transformers import util

from keywords_extraction import Algorithms
from articles.models import DitaTopic
from articles.models import DitaEntity
from articles.models import CreatedWork, CreatedWorkConfiguration
from articles.models import ImageSemanticLink
from articles.services.ontology import find_relationships

# from sitepage.models import

SPACE_CHAR = settings.NLP_SPACE_CHAR
LANGUAGE = settings.NLP_LANGUAGE
SIMILAR_THRESHOLD = settings.NLP_SIMILAR_THRESHOLD

ENTITY_RELATEDNESS_NUMBER = 5
TOPIC_N_NUMBER = 5000
BODY_WIDTH_1 = 3
BODY_WIDTH_2 = 5
TOPIC_CLUSTER_NUMBER = 5

@validate_arguments
def create_content(searchkeys: List[str], themingkeys: List[str], width: int):
  assert len(searchkeys) > 0, "There is no key for query topic"

  print('[INFO] Creating content with (searchkeys, themingkeys, width): ', searchkeys, themingkeys, width)

  choices = decide_topics(searchkeys=searchkeys, themingkeys=themingkeys, width=width)
  body_width = BODY_WIDTH_2 if width == 1 else BODY_WIDTH_1

  body = []
  for id in choices:
    body += proceed_content_idea(topic_id=id, themingkeys=themingkeys, width=body_width)

  if len(body) > 0:
    content_clusters = finetune_relevance(texts=body)
    texts = []
    for cluster in content_clusters:
      paragraphs = get_text(topic_ids=cluster)
      _text = SPACE_CHAR.join(paragraphs)
      _text = paraphrase(texts=_text)
      texts.append(_text)
    texts = '<br>'.join(texts)

    created_work = log_work(
          searchkeys=searchkeys,
          themingkeys=themingkeys,
          choices=choices,
          topics=body,
          body=texts,
        )
  else:
    created_work = None

  return created_work

def log_work(searchkeys, themingkeys, choices, topics, body):
  created = CreatedWork(
        prime_topics=';'.join([str(i) for i in choices]),
        topics=';'.join([str(i) for i in topics]),
        body=body,
      )
  created.save()

  configuration_objs = []
  for key in searchkeys:
    obj, _ = CreatedWorkConfiguration.objects.get_or_create(
        key=key,
        type=CreatedWorkConfiguration.Type.SEARCHING,
      )
    configuration_objs.append(obj)

  for key in themingkeys:
    obj, _ = CreatedWorkConfiguration.objects.get_or_create(
        key=key,
        type=CreatedWorkConfiguration.Type.THEMING,
      )
    configuration_objs.append(obj)

  created.by_configurations.set(configuration_objs)

  choice_objs = DitaTopic.objects.filter(id__in=choices).all()
  created.choices.set(choice_objs)

  return created

def decide_topics(searchkeys, themingkeys, width):
  print('[INFO] Decide topics based on (searchkeys, themingkeys): ', searchkeys, themingkeys)
  algorithms = Algorithms.getInstance(language=LANGUAGE)

  keys = searchkeys + themingkeys

  Q_object = None
  for key in keys:
    if Q_object is None:
      Q_object = Q(topic__contains=key)
    else:
      Q_object = Q_object | Q(topic__contains=key)

  for key in keys:
      Q_object = Q_object | Q(contexts__contains=key)

  candidate_topics = DitaTopic.objects.filter(Q_object)

  sql_tpl = """
              INNER JOIN
              (SELECT articles_createdwork_by_configurations.createdwork_id FROM articles_createdworkconfiguration
              LEFT JOIN articles_createdwork_by_configurations
              ON articles_createdwork_by_configurations.createdworkconfiguration_id = articles_createdworkconfiguration.id
              WHERE articles_createdworkconfiguration.key like %s AND articles_createdworkconfiguration.type like '{type}') tb{no}
              ON tb0.createdwork_id = tb{no}.createdwork_id
            """

  join_statements = """
                    (SELECT articles_createdwork_by_configurations.createdwork_id FROM articles_createdworkconfiguration
                    LEFT JOIN articles_createdwork_by_configurations
                    ON articles_createdwork_by_configurations.createdworkconfiguration_id = articles_createdworkconfiguration.id
                    WHERE articles_createdworkconfiguration.key like %s AND articles_createdworkconfiguration.type like 'SCH') tb0
                    """
  i = 0
  for key in searchkeys[1:]:
    i += 1
    join_statements += sql_tpl.format(**{'type': 'SCH', 'no': str(i)})
  for key in themingkeys:
    i += 1
    join_statements += sql_tpl.format(**{'type': 'THM', 'no': str(i)})


  final_sql_statements = f"""
                          SELECT chc.ditatopic_id FROM
                          (SELECT tb0.createdwork_id FROM
                          {join_statements}) ck
                          LEFT JOIN articles_createdwork_choices chc
                          ON ck.createdwork_id = chc.createdwork_id
                          """

  print('[INFO] final_sql_statements: ', final_sql_statements)

  with connection.cursor() as cursor:
    cursor.execute(final_sql_statements, keys)
    in_use_topics = cursor.fetchall()

  in_use_topics = [ row[0] for row in in_use_topics]

  topics = []
  idx = list(range(len(candidate_topics)))
  random.shuffle(idx)

  # Pick n number of random topics for processing
  for i in idx:
    top = candidate_topics[i]

    if top.id not in in_use_topics:
      topics.append(top)

    if len(topics) > TOPIC_N_NUMBER:
      break

  # add context score if search keys appear in original contexts of topic
  context_ratio = 0.75
  # add predicate score if search keys appear in knowledge_relatedness of topic
  predicate_ratio = 1.0
  # add theming score if theming keys are similar to knowledge_relatedness of topic
  theming_ratio = 1.25

  scores = {}
  for topic in topics:
    scores[topic.id] = 0

    related_doc = algorithms.spacy_nlp(topic.knowledge_relatedness)

    for k in searchkeys:
      if topic.contexts.find(k) != -1:
        scores[topic.id] += 1 * context_ratio
      if topic.knowledge_relatedness.find(k) != -1:
        scores[topic.id] += 1 * predicate_ratio

    for th in themingkeys:
      th_doc = algorithms.spacy_nlp(th)
      if th_doc.similarity(related_doc) > SIMILAR_THRESHOLD:
        scores[topic.id] += 1 * theming_ratio

  ranktable = sorted(scores, key=scores.get, reverse=True)

  best_topics = ranktable[0:width]
  print('[INFO] Completed decide_topics, topics: ', best_topics)

  return best_topics

def get_text(topic_ids):
  with connection.cursor() as cursor:
    tables = {
          'DitaTopic': DitaTopic.objects.model._meta.db_table,
        }
    sql_statements = """SELECT t.text FROM articles_ditatopic t WHERE t.id IN %s""".format(**tables)

    cursor.execute(sql_statements, [tuple(topic_ids)])
    results = cursor.fetchall()

  texts = []
  for item in results:
    texts.append(item[0])

  return texts

def proceed_content_idea(topic_id, themingkeys, width):
  topic = DitaTopic.objects.get(pk=topic_id)
  body = [topic_id]
  # TODO: The ontology algorithm needs to be improved to represent better writting idea
  entity_relationships = find_relationships(
        entity=topic.entity.text,
        threshold=ENTITY_RELATEDNESS_NUMBER,
      )
  entity_properties = list(entity_relationships.keys())[0:width]

  for reference in entity_properties:
    body += find_topics_about_entity(entity=reference, themingkeys=themingkeys, width=width)

  return body

def finetune_relevance(texts):
  """
    Instruction: https://github.com/UKPLab/sentence-transformers/blob/master/examples/applications/clustering/kmeans.py
  """
  assert isinstance(texts, list) and len(texts) > 0, "texts argument must be a non-empty list"

  if len(texts) == 1:
    return [texts]  # So it is a 1 cluster of 1 item
  algorithms = Algorithms.getInstance(language=LANGUAGE)

  corpus_embeddings = algorithms.sbert_encode(texts)

  num_clusters = TOPIC_CLUSTER_NUMBER
  is_short = len(texts) <= num_clusters
  if is_short:
    num_clusters = 2

  # perform kmean clustering
  clustering_model = KMeans(n_clusters=num_clusters)
  clustering_model.fit(corpus_embeddings)
  cluster_assignment = clustering_model.labels_

  clustered_sentences = [[] for i in range(num_clusters)]
  for sentence_id, cluster_id in enumerate(cluster_assignment):
    clustered_sentences[cluster_id].append(texts[sentence_id])

  clusters = sorted(clustered_sentences, key=lambda cluster: len(cluster), reverse=True)

  # exclude least member cluster, the assumption here is that least size means least relevance to the rest
  return clusters if is_short else clusters[0:-1]


def paraphrase(texts):
  algorithms = Algorithms.getInstance(language=LANGUAGE)

  return algorithms.transformer_summarize(texts=texts)


def find_topics_about_entity(entity, themingkeys, width, top_n=7):
  assert isinstance(entity, str), "Parameter entity must be a text, given: " + str(type(entity))
  assert isinstance(themingkeys, list), "Parameter themingkeys must be a list of text, given: " + str(type(themingkeys))

  print('[INFO] Find topics about entity, params: ', entity, themingkeys)

  algorithms = Algorithms.getInstance(language=LANGUAGE)
  doc = algorithms.spacy_nlp(entity)
  noun_phrases = list(doc.noun_chunks)
  if len(noun_phrases):
    root = noun_phrases[0].root
  else:
    root = entity

  with connection.cursor() as cursor:
    tables = {
          'DitaEntity': DitaEntity.objects.model._meta.db_table,
        }
    sql_statements = """SELECT ent.text FROM {DitaEntity} ent
                        GROUP BY ent.text
                        HAVING ent.text LIKE %s
                        ORDER BY count(ent.text) DESC
                        LIMIT 999;""".format(**tables)

    like_entity_arg = f"%{root}"
    cursor.execute(sql_statements, [like_entity_arg])
    similar_candidates = cursor.fetchall()

  scores = {}
  for ent in similar_candidates:
    scores[ent[0]] = doc.similarity(algorithms.spacy_nlp(ent[0]))

  ranktable = sorted(scores, key=scores.get, reverse=True)
  top_entities = tuple(ranktable[0:top_n])

  with connection.cursor() as cursor:
    tables = {
          'DitaTopic': DitaTopic.objects.model._meta.db_table,
          'candidate_maxnum': 999,
        }
    sql_statements = """SELECT top.id,  top.topic, top.knowledge_relatedness, top.contexts
                        FROM {DitaTopic} top
                        LEFT JOIN articles_ditaentity ent
                        ON top.entity_id = ent.id
                        WHERE ent.text IN %s
                        LIMIT {candidate_maxnum};""".format(**tables)

    cursor.execute(sql_statements, [top_entities])
    topic_candidates = cursor.fetchall()

  topic_ratio = 1.0
  relatedness_ratio = 0.75
  context_ratio = 0.35

  # score the candidate based on similarity between knowledge_relatedness and themingkeys
  theme_docs = [ algorithms.spacy_nlp(key) for key in themingkeys]

  print('[INFO] Calculate score for topic_candidates, len(topic_candidates): ', len(topic_candidates))
  scores = {}
  for row in topic_candidates:
    topic_id = row[0]
    scores[topic_id] = 0
    topic = row[1]
    relatedness = row[2]
    contexts = row[3].split(';')
    for thdoc in theme_docs:
      if thdoc.similarity(algorithms.spacy_nlp(topic)) > SIMILAR_THRESHOLD:
        scores[topic_id] += topic_ratio
      if thdoc.similarity(algorithms.spacy_nlp(relatedness)) > SIMILAR_THRESHOLD:
        scores[topic_id] += relatedness_ratio
      for cxt in contexts:
        if thdoc.similarity(algorithms.spacy_nlp(cxt)) > SIMILAR_THRESHOLD:
          scores[topic_id] += context_ratio

  ranktable = sorted(scores, key=scores.get, reverse=True)
  top_topics = ranktable[0:width]

  print('Completed finding topics about entity, top_topics: ', top_topics)

  return top_topics


class HashObjectTable:

  def __init__(self, list_of_objects, attr_as_key):
    self.indexes = {}

    for obj in list_of_objects:
      key = getattr(obj, attr_as_key)
      hashed = self.blake2b_hash(key)

      assert self.indexes.get(hashed) is None, f"String hashed is not unique, key: {key}, hashed {hashed}"

      self.indexes[hashed] = obj

  def blake2b_hash(self, text):
    return blake2b(text.encode(encoding='utf-8')).hexdigest()

  def get_item(self, key):
    hashed = self.blake2b_hash(key)

    return self.indexes[hashed]


def sbert_similarity_search(queries, corpus, top_n=3):
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  query_embeddings = algorithms.sbert_encode(queries)
  corpus_embeddings = algorithms.sbert_encode(corpus)

  # https://www.sbert.net/examples/applications/semantic-search/README.html#util-semantic-search
  search = util.semantic_search(
        query_embeddings=query_embeddings,
        corpus_embeddings=corpus_embeddings,
        top_k=3,
      )

  ranktable = {}
  for entry in search:
    for item in entry:
      corpus_id = item['corpus_id']
      if ranktable.get(corpus_id):
        ranktable[corpus_id] += 1
      else:
        ranktable[corpus_id] = 1

  desc_sort = sorted(ranktable, key=ranktable.get, reverse=True)
  top_n_sort = [corpus[id] for id in desc_sort]
  top_n_sort = top_n_sort[0:top_n]

  return top_n_sort


def pick_photo(searchkeys, n_images=1) -> ImageSemanticLink:
  """
  Three rounds of scoring to determine best matched image
  - Count search key appeances
  - SBert semantic search ranking
  - CLIP algorithm
  """

  print('[INFO] Picking photo, searchkeys: ', searchkeys)

  N_IMGSEMLINKS = 31

  algorithms = Algorithms.getInstance(language=LANGUAGE)
  translated_searchkeys = []
  for key in searchkeys:
    translated = algorithms.mbart_trainslate(text=key, source_lang=LANGUAGE, target_lang='en')
    translated = translated.replace('.', '')
    translated_searchkeys.append(translated)

  cfg = {
        'ImageSemanticLink': ImageSemanticLink.objects.model._meta.db_table,
        'LANGUAGE': 'dutch' if LANGUAGE == 'nl' else 'english'
      }

  candidates_round1 = {}
  with connection.cursor() as cursor:
    for key in translated_searchkeys:
      sql_statements = """SELECT id FROM {ImageSemanticLink}
                          WHERE to_tsvector('{LANGUAGE}', caption1) @@ plainto_tsquery('{LANGUAGE}', %s)
                          OR to_tsvector('{LANGUAGE}', caption2) @@ plainto_tsquery('{LANGUAGE}', %s) LIMIT 9999;""".format(**cfg)

      cursor.execute(sql_statements, [key, key])
      links = cursor.fetchall()

      for link in links:
        link_id = link[0]
        if candidates_round1.get(link_id, None):
          candidates_round1[link_id] += 1
        else:
          candidates_round1[link_id] = 1

  print('[INFO] Completed 1st round.')

  ranktable = sorted(candidates_round1, key=candidates_round1.get, reverse=True)
  imagesemanticlinks = ImageSemanticLink.objects.filter(id__in=ranktable[0:N_IMGSEMLINKS]).all()

  all_caption1 = [link.caption1 for link in imagesemanticlinks]
  all_caption2 = [link.caption2 for link in imagesemanticlinks]

  print(all_caption1)
  print(all_caption2)
  if len(all_caption1) <= 0 or len(all_caption2) <=0:
    return []

  caption1_hash_table = HashObjectTable(list_of_objects=imagesemanticlinks, attr_as_key='caption1')
  caption1_search = sbert_similarity_search(queries=translated_searchkeys, corpus=all_caption1, top_n=5)
  top_n_respective_to_caption1 = [caption1_hash_table.get_item(text) for text in caption1_search]

  caption2_hash_table = HashObjectTable(list_of_objects=imagesemanticlinks, attr_as_key='caption2')
  caption2_search = sbert_similarity_search(queries=translated_searchkeys, corpus=all_caption2, top_n=5)
  top_n_respective_to_caption2 = [caption2_hash_table.get_item(text) for text in caption2_search]

  top_n_links = top_n_respective_to_caption1

  # To remove duplication
  ids = [link.id for link in top_n_links]
  for link in top_n_respective_to_caption2:
    if link.id not in ids:
      top_n_links.append(link)

  print('[INFO] Completed 2nd round.')

  # To retrieve link by id
  indextable = {}
  for link in top_n_links:
    indextable[link.id] = link

  threshold = 0.75
  device = 'cpu'
  model, preprocess = clip.load("ViT-B/32", device=device)
  text = clip.tokenize(translated_searchkeys).to(device)

  scoretable = {}
  # Init scores at zero
  for link in top_n_links:
    scoretable[link.id] = 0

  with torch.no_grad():
    for link in top_n_links:
      # fpath = link.image.file.path
      image = preprocess(PILImage.open(link.image.file)).unsqueeze(0).to(device)
      image_features = model.encode_image(image)
      text_features = model.encode_text(text)
      logits_per_image, logits_per_text = model(image, text)
      probs = logits_per_image.softmax(dim=-1).cpu().numpy()

      for prob in probs[0]:
        if prob > threshold:
          scoretable[link.id] += prob

  ranktable = sorted(scoretable, key=scoretable.get, reverse=True)
  top_ones = ranktable[0:n_images]

  imagesemanticlinks = [ indextable[id] for id in top_ones ]

  print('[INFO] Completed 3rd round.')

  return imagesemanticlinks

