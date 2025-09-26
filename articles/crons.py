from django.core import management
from django.conf import settings
from django_cron import CronJobBase, Schedule


class BlogContentGenerator(CronJobBase):
    RUN_EVERY_MINS = 10
    schedule = Schedule(run_every_mins=RUN_EVERY_MINS)
    code = 'articles.crons.BlogContentGenerator'

    def do(self):
        management.call_command('generate_blog_content')
