from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from .models import Post


# Отправка уведомлений при добавлении постов в избранную категорию
@receiver(m2m_changed, sender=Post.category.through)
def notify_subscribers(sender, instance, action, **kwargs):
    if action == 'post_add':
        subscribers = set()
        for category in instance.category.all():
            subscribers.update(category.subscribers.all())

        for user in subscribers:
            html_content = render_to_string(
                'emails/notify_subscribers.html',
                {
                    'post': instance,
                    'user': user,}
            )

            msg = EmailMultiAlternatives(
                subject=f'{instance.name}',
                body=html_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email],
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()


