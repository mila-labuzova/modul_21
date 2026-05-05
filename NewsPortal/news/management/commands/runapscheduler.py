import logging
from django.conf import settings
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore
from news.scheduler import weekly_digest

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Запуск планировщика задач.'

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), 'default')

        scheduler.add_job(
            weekly_digest,
            trigger=CronTrigger(day_of_week='sun', hour='19', minute='00'),
            id='weekly_digest',
            max_instances=1,
            replace_existing=True,
        )
        logger.info(
            'Added weekly job: "weekly_digest".'
        )

        try:
            logger.info('Starting scheduler...')
            scheduler.start()
        except KeyboardInterrupt:
            logger.info('Stopping scheduler...')
            scheduler.shutdown()
            logger.info('Scheduler shut down successfully!')

