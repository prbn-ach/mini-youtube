from django.shortcuts import render
from django.views.generic import TemplateView,ListView,DetailView,CreateView,View
from django.utils import timezone
from datetime import timedelta
from .models import Post
# from newspaper.forms import ContactForm,NewsletterForm
# from django.contrib import messages
# from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy,reverse
from django.views.generic.edit import FormMixin
# from .forms import CommentForm
from django.http import JsonResponse
from django.core.paginator import PageNotAnInteger, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
# Create your views here.



class ExploreView(ListView):
    model = Post
    template_name = "mini_yt/explore.html"
    context_object_name = "posts"
    paginate_by = 3
    def get_queryset(self):
        return Post.objects.filter(
            posted_at__isnull=False).order_by("-posted_at","views_count")
class PostDetailView(DetailView):
    model = Post
    template_name = "mini_yt/post-detail.html"
    context_object_name = "post"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.object = self.get_object()
        current_post = self.object
        current_post.views_count +=1
        current_post.save()
        return context
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    post.like_count += 1
    post.save()
    return redirect('post-detail', pk=pk)
def dislike_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    post.dislike_count += 1
    post.save()
    return redirect('post-detail', pk=pk)
  
    