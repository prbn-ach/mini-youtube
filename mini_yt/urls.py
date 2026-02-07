from django.urls import path
from django.urls import path
from mini_yt import views
urlpatterns = [
    path("",views.ExploreView.as_view(),name="explore"),
    path("post-detail/<int:pk>/",views.PostDetailView.as_view(),name="post-detail"),
    path("like/<int:pk>/", views.like_post, name="like"),
    path("dislike/<int:pk>/", views.dislike_post, name="dislike"),
    path("upload/",views.VideoUploadView.as_view(),name="upload"),
    path('subscribe/<int:user_id>/', views.toggle_subscribe, name='toggle-subscribe'),
    path('channel/<int:pk>/', views.ChannelDetailView.as_view(), name='channel-detail'),
    path('like/<int:pk>/', views.toggle_like, name='toggle-like'),
    path('dislike/<int:pk>/', views.toggle_dislike, name='toggle-dislike'),
    path('subscriptions/', views.SubscriptionFeedView.as_view(), name='subscriptions-feed'),
    path('search/', views.search_view, name='search'),
]