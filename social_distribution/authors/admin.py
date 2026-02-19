from django.contrib import admin
from .models import Author, Follow, FriendRequest

admin.site.register(Author)
admin.site.register(Follow)
admin.site.register(FriendRequest)
