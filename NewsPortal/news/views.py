from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.conf import settings
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, redirect

from .models import Post, Category
from .filters import PostFilter
from .forms import PostForm


class PostList(ListView):
    model = Post
    ordering = '-date_add'
    template_name = 'news/post_list.html'
    context_object_name = 'post_list'
    paginate_by = 10


class PostDetail(DetailView):
    model = Post
    template_name = 'news/post_detail.html'
    context_object_name = 'post_detail'


class PostSearch(ListView):
    model = Post
    ordering = '-date_add'
    template_name = 'news/post_search.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        self.post_filtered = PostFilter(self.request.GET, queryset)
        return self.post_filtered.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['post_filtered'] = self.post_filtered
        return context


class PostCreate(PermissionRequiredMixin, CreateView):
    permission_required = ('news.add_post',)
    form_class = PostForm
    model = Post
    template_name = 'news/post_create.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        if 'articles' in self.request.path:
            post.type = 'AR'
        return super().form_valid(form)


class PostEdit(PermissionRequiredMixin, UpdateView):
    permission_required = ('news.change_post',)
    form_class = PostForm
    model = Post
    template_name = 'news/post_edit.html'
    context_object_name = 'post'


class PostDelete(PermissionRequiredMixin, DeleteView):
    permission_required = ('news.delete_post',)
    model = Post
    template_name = 'news/post_delete.html'
    context_object_name = 'post'
    success_url = reverse_lazy('post_list')


class CategoryList(ListView):
    model = Category
    ordering = 'name'
    template_name = 'news/category_list.html'
    context_object_name = 'categories'


class PostsByCategory(ListView):
    model = Post
    ordering = '-date_add'
    template_name = 'news/posts_by_category.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        self.category = get_object_or_404(Category, id=self.kwargs['pk'])
        return Post.objects.filter(category=self.category)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context


@login_required
def subscribe(request, pk):
    category = Category.objects.get(pk=pk)
    category.subscribers.add(request.user)

    html_content = (
        f'<p>Привет, {request.user.username}!</p>'
        '<p>Вы подписались на рассылку от</p>'
        f'<a href="http://127.0.0.1:8000/">Новостного портала</a>'
    )
    send_mail(
        subject='Подписка на рассылку!',
        message='Вы подписались на рассылку от Новостного портала',
        html_message=html_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[request.user.email],
    )

    return redirect(request.META.get('HTTP_REFERER'))


@login_required
def unsubscribe(request, pk):
    category = Category.objects.get(pk=pk)
    category.subscribers.remove(request.user)

    html_content = (
        f'<p>Привет, {request.user.username}!</p>'
        '<p>Вы отписались от рассылки на</p>'
        f'<a href="http://127.0.0.1:8000/">Новостном портале</a>'
    )
    send_mail(
        subject='Вы отписались от рассылки!',
        message='Вы отписались от рассылки от Новостного портала',
        html_message=html_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[request.user.email],
    )

    return redirect(request.META.get('HTTP_REFERER'))

