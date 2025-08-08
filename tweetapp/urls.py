from django.contrib import admin
from django.urls import path
from . import views
from .views import CustomLoginView

urlpatterns = [
    #path('', views.index, name='index'),
    path('', views.tweet_list, name='tweet_list'),
    path('create/', views.tweet_create, name='tweet_create'),
    path('<int:tweet_id>/edit/', views.tweet_edit, name='tweet_edit'),
    path('<int:tweet_id>/delete/', views.tweet_delete, name='tweet_delete'),
    path('<int:tweet_id>/', views.tweet_detail, name='tweet_detail'),
    path('admin/', admin.site.urls),
    path('register/', views.user_registration, name='user_registration'),
    path('login/', views.user_login, name='user_login'),
    path('logout/', views.user_logout, name='user_logout'),
    path('<int:tweet_id>/like/', views.like_tweet, name='like_tweet'),
    path('test/', views.like_tweet, name='test_view'),
    #path('<int:tweet_id>/comment/', views.add_comment, name='add_comment'),
    #path('login/', CustomLoginView.as_view(template_name='registration/login.html'), name='login'),
    #path('logout/', views.logout_view, name='logout'),
]