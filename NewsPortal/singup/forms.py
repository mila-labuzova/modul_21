from django.contrib.auth.forms import UserCreationForm
from django import forms
from django.contrib.auth.models import User
from allauth.account.forms import SignupForm
from django.contrib.auth.models import Group
from django.conf import settings
from django.core.mail import send_mail


class SignUpForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Имя пользователя'
        self.fields['email'].label = 'Адрес электронной почты'
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Подтвердите пароль'
        self.fields['username'].help_text = ''
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''

    email = forms.EmailField()

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class CustomSignupForm(SignupForm):

    def save(self, request):
        user = super(CustomSignupForm, self).save(request)
        common_group = Group.objects.get(name='common')
        common_group.user_set.add(user)


# Я сначала реализовала приветственное письмо при регистрации таким способом
# Затем объединила приветственное письмо с подтверждением аккаунта через пакет allauth,
# но и этот код решила оставить для проверки

        html_content = (
            f'<p>Привет, {user.username}!</p>'
            '<p>Вы успешно прошли регистрацию на</p>'
            f'<a href="http://127.0.0.1:8000/">Новостном портале</a>'
        )

        send_mail(
            subject='Регистрация на Новостном Портале',
            message=f'Привет, {user.username}! Вы успешно прошли регистрацию на Новостном портале',
            html_message=html_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )

        return user
