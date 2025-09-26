from django.core import management
from django_cron import CronJobBase, Schedule

from .models import Material

class ImportMaterial(CronJobBase):
    RUN_EVERY_MINS = 24 * 60
    RUN_AT_TIMES = ['1:30']

    schedule = Schedule(run_every_mins=RUN_EVERY_MINS, run_at_times=RUN_AT_TIMES)
    code = 'materials.crons.ImportMaterial'

    def do(self):
        pass
        # Material.import_all_materials()
