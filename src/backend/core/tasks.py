from celery import shared_task

from . import notifications


@shared_task
def deliver_notification(notification_id):
    notifications.deliver(notification_id)


@shared_task
def requeue_pending():
    notifications.requeue_due()
