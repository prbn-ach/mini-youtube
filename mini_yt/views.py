from django.shortcuts import render
from django.views.generic import TemplateView,ListView,DetailView,CreateView,View
from django.utils import timezone
from datetime import timedelta
from .models import Post,UserProfile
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
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import VideoUploadForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
# Create your views here.



class ExploreView(ListView):
    model = Post
    template_name = "mini_yt/explore.html"
    context_object_name = "posts"
    paginate_by = 4
    def get_queryset(self):
        return Post.objects.all().order_by("-views_count","-posted_at")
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
class VideoUploadView(LoginRequiredMixin, View):
    def get(self, request):
        form = VideoUploadForm()
        return render(request, 'mini_yt/upload.html', {'form': form})

    def post(self, request):
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video_post = form.save(commit=False)
            # Link the video to the logged-in user's profile
            video_post.channel_name = request.user
            video_post.posted_at = timezone.now()
            video_post.save()
            return redirect('explore')
        return render(request, 'mini_yt/upload.html', {'form': form})
@login_required
def toggle_subscribe(request, user_id):
    # The person we want to subscribe to
    target_user = get_object_or_404(User, id=user_id)
    target_profile = target_user.userprofile
    
    # The person currently logged in
    my_profile = request.user.userprofile

    if my_profile == target_profile:
        # Prevent users from subscribing to themselves
        return redirect('post-detail', pk=...) # Or wherever they were

    if target_profile in my_profile.following.all():
        my_profile.following.remove(target_profile)
    else:
        my_profile.following.add(target_profile)

    # Redirect back to the page we came from
    return redirect(request.META.get('HTTP_REFERER', 'explore'))
class ChannelDetailView(DetailView):
    model = User
    template_name = 'mini_yt/channel_detail.html'
    context_object_name = 'channel_user' # This is the user whose channel we are viewing

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Fetch only the videos uploaded by this specific user
        # 'channel_name' matches the ForeignKey field in your Post model
        context['channel_videos'] = Post.objects.filter(channel_name=self.object).order_by('-posted_at')
        return context
    