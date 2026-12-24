from celery import shared_task

from . import notifications, reports
from .telegram_api import TelegramError, send_message


@shared_task
def deliver_notification(notification_id):
    notifications.deliver(notification_id)


@shared_task
def requeue_pending():
    notifications.requeue_due()


@shared_task
def daily_report():
    reports.send_daily_report()


@shared_task
def alert_failed_messages():
    reports.alert_failed()


@shared_task(bind=True, max_retries=5)
def send_code_message(self, chat_id, text):
    """Codes are short-lived, so retries are quick and they are not kept in the Notification table."""
    try:
        send_message(chat_id, text)
    except TelegramError as error:
        if not error.permanent:
            raise self.retry(exc=error, countdown=5)
        raise
