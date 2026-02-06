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

# Create your views here.
class ExploreView(TemplateView):
    template_name = "mini_yt/explore.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["posts"] = Post.objects.filter(published_at__isnull=False, status="active").order_by("-published_at","-views_count")
        return context
    