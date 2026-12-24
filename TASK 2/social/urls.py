from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name='home'),

    path('register/', views.register, name='register'),

    path('login/', views.user_login, name='login'),

    path('logout/', views.user_logout, name='logout'),
    path('profile/<str:username>/',views.profile,name='profile'),
    path('edit-profile/',views.edit_profile,name='edit_profile'),
    path('create-post/', views.create_post, name='create_post'),
    path('edit-post/<int:post_id>/', views.edit_post, name='edit_post'),
    path('delete-post/<int:post_id>/', views.delete_post, name='delete_post'),
    path('like-post/<int:post_id>/',views.like_post,name='like_post'),
    path('unlike-post/<int:post_id>/',views.like_post,name='unlike_post'),
    path('add-comment/<int:post_id>/',views.add_comment,name='add_comment'),
    path('delete-comment/<int:comment_id>/',views.delete_comment,name='delete_comment'),
    path('follow/<str:username>/',views.follow_user,name='follow_user'),
    path('unfollow/<str:username>/',views.unfollow_user,name='unfollow_user'),
    path('search/', views.search_users, name='search_users'),
]