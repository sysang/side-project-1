import sys
import re
import json

from pathlib import Path
from urllib import parse

from django.core.management.base import BaseCommand, CommandError

from newspaper import Article

from articles.feeding_helper_functions import save_dita_entity
from articles.models import FeedContentLog
from articles.models import DitaEntity


def is_jsonline_file(fname):
  is_jlext_p = re.compile('\.jl$')

  return is_jlext_p.search(fname) is not None

def is_file_of_raw_html_content(fname):
  p = re.compile('^raw_html\w+\.jl$')

  return p.search(fname) is not None

def extract_text(html_text):
    article = Article(url='')
    article.set_html(html_text)
    article.parse()

    return article.text

class Command(BaseCommand):
  def get_created_ids(self, result):
    created_ids = []
    for record in result:
      created_ids.append(record.id)

    return created_ids

  def handle(self, *args, **options):
    current_path = Path(__file__)
    warehouse_dir = current_path.parent.parent.parent.parent.joinpath('scraping/warehouse3')
    is_raw = False

    for file in warehouse_dir.iterdir():
      if (not file.is_file()
          or not is_jsonline_file(file.name)
          or FeedContentLog.is_file_digested(file=file.name)):
          continue

      is_raw = False
      if is_file_of_raw_html_content(file.name):
        is_raw = True

      print('[INFO] Start processing file: ', file.name)
      reader = open(file.absolute(), 'r')
      pages = reader.readlines()

      log = FeedContentLog(file=file.name, type='entity')
      result = []

      try:
        for page in pages:
          page_data = json.loads(page)
          url = page_data['source']
          text = page_data['text']

          if not text:
            continue

          if DitaEntity.is_page_digested(url=url):
            continue

          if is_raw:
            text = extract_text(text)

          print('\t- process: ', url)
          created = save_dita_entity(content=text, url=url)
          result += self.get_created_ids(result=created)

        log.set_finished(result=result)

      except Exception as e:
        tb = sys.exc_info()[2]
        e.with_traceback(tb)
        info = url if 'url' in locals() else file.name
        log.set_error(error=e, result=result, url=info)

      log.save()
      reader.close()




