from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.contrib.auth.models import User, Group
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.conf import settings

from .forms import SignUpForm


class SignUpView(CreateView):
    model = User
    template_name = 'singup/signup.html'
    form_class = SignUpForm
    success_url = reverse_lazy('profile')


def confirm_logout(request):
    return render(request, template_name='singup/confirm_logout.html')


@login_required
def upgrade_me(request):
    user = request.user
    authors_group = Group.objects.get(name='authors')
    if not request.user.groups.filter(name='authors').exists():
        authors_group.user_set.add(user)

        html_content = (
            f'<p>Привет, {user.username}!</p>'
            '<p>Поздравляем! Вы стали автором на</p>'
            f'<a href="http://127.0.0.1:8000/">Новостном портале</a>'
            '<p>Теперь Вы можете создавать собственные новости и статьи. Попробуйте уже сейчас!</p>'
            f'<p><a href="http://127.0.0.1:8000/news/news/create/">Создать новость</a></p>'
            f'<p><a href="http://127.0.0.1:8000/news/articles/create/">Создать статью</a></p>'
        )

        send_mail(
            subject='Вы стали автором!',
            message=f'Поздравляем, {user.username}! Вы стали автором на Новостном портале. Теперь Вы можете создавать собственные новости и статьи. Попробуйте уже сейчас!',
            html_message=html_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
    return redirect('/')

