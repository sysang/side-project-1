import time
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.core.files import File
from django.core.files.images import ImageFile

from articles.image_captioning import caption
from articles.models.image import CustomImage, ImageSemanticLink

from keywords_extraction import Algorithms
from keywords_extraction.default_model_name import EN_SPACY_MODEL

import spacy

LANGUAGE = settings.NLP_LANGUAGE
image_ext_pattern = re.compile('\.(png|jpg|jpeg|gif)$')
SPACE_CHAR = "\u0020"

def is_image_file(fname):
  return image_ext_pattern.search(fname) is not None

def get_hashed_uri(fname):
  return image_ext_pattern.sub('', fname)

def is_file_digested(hashed_uri):
    return ImageSemanticLink.objects.filter(hashed_uri=hashed_uri).exists()

def extract_english_phrases(text):
  print('input text: ', text)
  nlp = spacy.load(EN_SPACY_MODEL)
  doc = nlp(text)

  phrases = []
  for chunk in doc.noun_chunks:
    phrase = []
    for token in chunk:
      if token.is_stop:
        continue
      phrase.append(str(token))

    if len(phrase) == 0:
      continue

    phrase = SPACE_CHAR.join(phrase)

    if phrase not in phrases:
      phrases.append(phrase)

  return phrases

def translate_english(text):
  # currently CLIP model has not support language other than English
  # so translate to english will return original one instead of:
  # `return algorithms.mbart_trainslate(text)`

  return text


class Command(BaseCommand):

  def handle(self, *args, **options):
    # design Image model
    # migrate changes to db
    # iterate all file in imagestock
    # query db against hashed_url to check if file exists
    # generate caption
    # extract nounphrase from caption
    # translate caption to nl
    # persist image object to db

    algorithms = Algorithms.getInstance(language=LANGUAGE)

    current_path = Path(__file__)
    imagestock_dir = current_path.parent.parent.parent.parent.joinpath('scraping/imagestock/full')

    for file in imagestock_dir.iterdir():
      if not file.is_file() or not is_image_file(file.name):
        continue

      hashed_uri = get_hashed_uri(file.name)
      if is_file_digested(hashed_uri=hashed_uri):
        print('[INFO] Skip ', file.name)
        time.sleep(0.001)
        continue

      fpath = file.absolute()
      print('[INFO] Working on file: ', fpath)

      orig_caption1, orig_caption2 = caption(fpath)
      print('[INFO] Original Caption 1: ', orig_caption1)
      print('[INFO] Original Caption 2: ', orig_caption2)

      if LANGUAGE == 'en':
        caption1 = orig_caption1
        caption2 = orig_caption2
      else:
        caption1 = translate_english(orig_caption1)
        caption2 = translate_english(orig_caption2)

      image_semantic_link = ImageSemanticLink(
            orig_caption1=orig_caption1,
            orig_caption2=orig_caption2,
            caption1=caption1,
            caption2=caption2,
            hashed_uri=hashed_uri,
          )
      image_semantic_link.set_hashed_caption1(caption1)
      image_semantic_link.set_hashed_caption2(caption2)

      if image_semantic_link.exists():
        continue

      # TODO: 1) Implement transaction 2) Handle database error case -> remove saved file
      f = open(fpath, 'rb')
      djfile = ImageFile(f)
      image_model_obj = CustomImage(
            title=hashed_uri,
          )

      image_semantic_link.image= image_model_obj

      image_model_obj.file.save(file.name, djfile)
      image_semantic_link.save()

      f.close()
