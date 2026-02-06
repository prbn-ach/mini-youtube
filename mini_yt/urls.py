from django.urls import path
from django.urls import path
from mini_yt import views
urlpatterns = [
    path("",views.ExploreView.as_view(),name="explore"),
    path("post-detail/<int:pk>/",views.PostDetailView.as_view(),name="post-detail"),
    path("like/<int:pk>/", views.like_post, name="like"),
    path("dislike/<int:pk>/", views.dislike_post, name="dislike"),
    # path("subscribe/<int:pk>/", views.subscribe, name="subscribe"),
]