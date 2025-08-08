from django.contrib import admin
from .models import Tweet, Profile,Like, Comment

# Register your models here.

admin.site.register(Tweet)
admin.site.register(Profile)
admin.site.register(Like)
admin.site.register(Comment)