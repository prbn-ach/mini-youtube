from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class TimeStampModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Post(TimeStampModel):
    title = models.CharField(max_length=200)
    thumbnail = models.ImageField(upload_to="thumbnails/%Y/%m/%d",blank=False)
    video_file = models.FileField(upload_to="videos/%Y/%m/%d", blank=False)
    channel_name = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    posted_at=models.DateTimeField(null=True,blank=True)
    liked_by = models.ManyToManyField(User, related_name='video_likes', blank=True)
    disliked_by = models.ManyToManyField(User, related_name='video_dislikes', blank=True)
    viewed_by = models.ManyToManyField(User, related_name='video_views', blank=True)

    # Methods to replace the old integer fields
    def total_likes(self):
        return self.liked_by.count()

    def total_dislikes(self):
        return self.disliked_by.count()

    def total_views(self):
        return self.viewed_by.count()
    description = models.TextField()
    def __str__(self):
        return self.title
class UserProfile(TimeStampModel):
    channel_name = models.OneToOneField("auth.User",on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to="profile_pictures/%Y/%m/%d", blank=False)
    biography = models.TextField()
    following = models.ManyToManyField(
        'self', 
        related_name='followers', 
        symmetrical=False, 
        blank=True
    )
    
    def __str__(self):
        return self.channel_name.username
class Comment(TimeStampModel):
    # Added related_name='comments'
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    channel_name = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    content = models.TextField(default='')