from django.db import connection
from django.conf import settings

from articles.models import DitaEntity
from keywords_extraction import Algorithms
from articles.feeding_helper_functions import accumulate_similar_keywords, compute_similarity_using_spacy_algo

LANGUAGE = settings.NLP_LANGUAGE


def find_relationships(entity: str, threshold: int):
  with connection.cursor() as cursor:
    tables = {
          'DitaEntity': DitaEntity.objects.model._meta.db_table,
        }

    sql_statements = """SELECT queryent.text relationship, count(queryent.text) frequency
                        FROM {DitaEntity} queryent
                        WHERE queryent.doc_uuid IN
                            (
                              SELECT ent.doc_uuid
                              FROM {DitaEntity} ent
                              WHERE ent.text LIKE %s
                            )
                          AND queryent.text NOT LIKE %s
                        GROUP BY queryent.text
                        HAVING count(queryent.text) > %s
                        ORDER BY frequency DESC;""".format(**tables)


    like_entity_arg = f"%{entity}"
    cursor.execute(sql_statements, [like_entity_arg, like_entity_arg, threshold])
    result = cursor.fetchall()

  SIMILAR_THRESHOLD = 0.85
  algorithms = Algorithms.getInstance(language=LANGUAGE)
  entity_doc = algorithms.spacy_nlp(entity)

  relationships = {}
  # exclude similar entity from relationship index
  for rel, weight in result:
    doc = algorithms.spacy_nlp(rel)
    if entity_doc.similarity(doc) > SIMILAR_THRESHOLD:
      continue
    relationships[rel] = weight


  relationships = accumulate_similar_keywords(
        _keywords=relationships,
        _similar_threshold=SIMILAR_THRESHOLD,
        compute_similarity_fn=compute_similarity_using_spacy_algo,
      )

  return relationships
