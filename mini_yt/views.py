from django.shortcuts import render
from django.views.generic import TemplateView,ListView,DetailView,CreateView,View
from django.utils import timezone
from datetime import timedelta
from .models import Post,UserProfile,Comment
# from newspaper.forms import ContactForm,NewsletterForm
# from django.contrib import messages
# from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy,reverse
from django.views.generic.edit import FormMixin
from django.http import JsonResponse
from django.core.paginator import PageNotAnInteger, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import VideoUploadForm,CommentForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Count
# Create your views here.



class ExploreView(ListView):
    model = Post
    template_name = "mini_yt/explore.html"
    context_object_name = "posts"
    def get_queryset(self):
        # We 'annotate' each post with a count of its viewed_by relationship
        return Post.objects.annotate(
            num_views=Count('viewed_by')
        ).order_by("-num_views", "-posted_at")
# mini_yt/views.py
from django.shortcuts import redirect

class PostDetailView(DetailView):
    model = Post
    template_name = "mini_yt/post-detail.html"
    context_object_name = "post"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pass the form to the template
        context['comment_form'] = CommentForm()
        # Fetch existing comments for this video
        context['comments'] = self.object.comments.all().order_by('-created_at')
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        self.object = self.get_object()
        form = CommentForm(request.POST)
        
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = self.object  # Link to the video
            
            # FIX: Assign the user to the field name in your model
            comment.channel_name = request.user 
            
            comment.save()
            return redirect('post-detail', pk=self.object.pk)
    
        return self.get(request, *args, **kwargs)
    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        
        # Check if the user is authenticated to track the view
        if request.user.is_authenticated:
            # .add() automatically handles duplicates (won't add the same user twice)
            self.object.viewed_by.add(request.user)
        
        context = self.get_context_data(object=self.object)
        context['comments'] = self.object.comments.all().order_by('-created_at')
        return self.render_to_response(context)
@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user

    if user in post.liked_by.all():
        # If they already liked it, clicking again "un-likes" it
        post.liked_by.remove(user)
    else:
        # Add the like and ensure the dislike is removed (mutual exclusivity)
        post.liked_by.add(user)
        post.disliked_by.remove(user)

    return redirect('post-detail', pk=pk)

@login_required
def dislike_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user

    if user in post.disliked_by.all():
        # If they already disliked it, clicking again removes it
        post.disliked_by.remove(user)
    else:
        # Add the dislike and ensure the like is removed
        post.disliked_by.add(user)
        post.liked_by.remove(user)

    return redirect('post-detail', pk=pk)

@login_required
def toggle_like(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required'}, status=403)
    post = get_object_or_404(Post, pk=pk)
    user = request.user
    if user in post.liked_by.all():
        post.liked_by.remove(user)
        liked = False
    else:
        post.liked_by.add(user)
        post.disliked_by.remove(user) # Remove dislike if it exists
        liked = True
    
    return JsonResponse({
        'liked': liked,
        'likes_count': post.total_likes(),
        'dislikes_count': post.total_dislikes(),
    })

@login_required
def toggle_dislike(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user
    if user in post.disliked_by.all():
        post.disliked_by.remove(user)
        disliked = False
    else:
        post.disliked_by.add(user)
        post.liked_by.remove(user) # Remove like if it exists
        disliked = True

    return JsonResponse({
        'disliked': disliked,
        'likes_count': post.total_likes(),
        'dislikes_count': post.total_dislikes(),
    })

@login_required
def toggle_subscribe(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    my_profile = request.user.userprofile
    target_profile = target_user.userprofile

    if my_profile == target_profile:
        return JsonResponse({'error': 'Self-sub forbidden'}, status=400)

    if target_profile in my_profile.following.all():
        my_profile.following.remove(target_profile)
        is_subbed = False
    else:
        my_profile.following.add(target_profile)
        is_subbed = True

    return JsonResponse({
        'is_subscribed': is_subbed,
        'follower_count': target_profile.followers.count()
    })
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
class SubscriptionFeedView(LoginRequiredMixin, ListView):
    model = Post
    template_name = 'mini_yt/subscriptions.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        # 1. Get the current user's profile
        user_profile = self.request.user.userprofile
        
        # 2. Get the list of channels (Users) you are following
        subscribed_channels = user_profile.following.all().values_list('channel_name', flat=True)
        
        # 3. Filter posts where the author is in that list
        return Post.objects.filter(channel_name__in=subscribed_channels).order_by('-posted_at')   
def search_view(request):
    query = request.GET.get('q') # This matches the 'name' attribute in your HTML input
    results = []
    
    if query:
        # Filter ONLY by title, case-insensitive
        results = Post.objects.filter(title__icontains=query).order_by('-posted_at')
    
    return render(request, 'mini_yt/search_results.html', {
        'results': results, 
        'query': query
    })
@login_required
def post_comment_ajax(request, pk):
    if request.method == "POST":
        post_obj = get_object_or_404(Post, pk=pk)
        content = request.POST.get('content')
        
        if content:
            comment = Comment.objects.create(
                post=post_obj,
                channel_name=request.user,
                content=content
            )
            return JsonResponse({
                'success': True,
                'username': comment.channel_name.username,
                'content': comment.content,
                'created_at': "Just now"
            })
    return JsonResponse({'success': False}, status=400)