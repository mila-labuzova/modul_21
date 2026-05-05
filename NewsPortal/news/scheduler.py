import datetime
from django.utils import timezone
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth.models import User
from .models import Post
from django.conf import settings


def weekly_digest():
    last_week = timezone.now() - datetime.timedelta(days=7)

    for user in User.objects.all():
        posts = Post.objects.filter(
            category__subscribers=user,
            date_add__gte=last_week
        ).distinct()

        if posts.exists():
            html_content = render_to_string(
                'emails/weekly_digest.html',
                {
                    'user': user,
                    'posts': posts,
                }
            )

            msg = EmailMultiAlternatives(
                subject='Подборка новых постов за неделю',
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email],
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()
