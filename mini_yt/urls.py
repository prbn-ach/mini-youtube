from django.urls import path
from django.urls import path
from mini_yt import views
urlpatterns = [
    path("",views.ExploreView.as_view(),name="explore"),
    path("post-detail",views.PostDetailView.as_view(),name="post-detail"),
]