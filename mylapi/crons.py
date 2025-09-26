from django.core import management
from django.conf import settings
from django_cron import CronJobBase, Schedule


class Backup(CronJobBase):
    RUN_EVERY_MINS = 7 * 24 * 60
    RUN_AT_TIMES = ['1:00']

    schedule = Schedule(run_every_mins=RUN_EVERY_MINS, run_at_times=RUN_AT_TIMES)
    code = 'mylapi.crons.Backup'

    def do(self):
        pass
        # management.call_command('dbbackup')
