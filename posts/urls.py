from django.urls import path
from .views import (
    BlogListView,
    BlogDetailView,
    UserBlogsView,
    BlogCRUDView
)

urlpatterns = [
    path('blogs/', BlogListView.as_view()),
    path('blogs/<int:id>/', BlogDetailView.as_view()),
    path('users/<int:user_id>/', UserBlogsView.as_view()),
    path('users/<int:user_id>/blogs/<int:blog_id>/', BlogCRUDView.as_view()),
]
