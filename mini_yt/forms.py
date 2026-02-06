from django import forms
from .models import Post

class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['video_file', 'title', 'description','thumbnail']
        