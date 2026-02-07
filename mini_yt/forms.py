from django import forms
from .models import Post,Comment

class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['video_file', 'title', 'description','thumbnail']
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment 
        fields = ["content"] 
        