import sys
import traceback

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from articles.models import BlogContentGenerator


class Command(BaseCommand):

  def handle(self, *args, **options):
      generators = BlogContentGenerator.objects.filter(status__exact=BlogContentGenerator.StatusCode.PENDING).all()

      for generator in generators:
        generator.execute()
