from django.db import models
from django.contrib.auth.models import User
import PIL
import uuid

# Create your models here.

class Tweet(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(max_length= 360)  # Assuming a tweet can be up to 360 characters
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)  # Optional photo field
    is_public = models.BooleanField(default=True)  # Public or private tweet
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}: {self.content[:20]}..."  # Display first 20 characters of the tweet content
    
    #added thiese functions bellow
    def like_count(self):
        return self.likes.count()
    
    def user_has_liked(self, user):
        if user.is_authenticated:
            return self.like_set.filter(user=user).exists()
        return False
    
    #def comment_count(self):
        #return self.comments.count()
    
    #def get_comments(self):
        #return self.comments.all().order_by('-created_at')
    #------------------------------------------------
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return self.user.username
    

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tweet = models.ForeignKey(Tweet, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'tweet')  # Prevent duplicate likes

    def __str__(self):
        return f"{self.user.username} likes {self.tweet}"
    

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tweet = models.ForeignKey(Tweet, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=360)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}: {self.content[:20]}..."