from django.db import models
from django.contrib.auth.models import User
import uuid

class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    serial = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    display_name = models.CharField(max_length=200)
    github = models.URLField(blank=True)
    profile_image = models.URLField(blank=True)
    description = models.TextField(blank=True)

    def fqid(self):
        return f"http://localhost:8000/api/authors/{self.serial}"

# authors/models.py — add these two models

class Follow(models.Model):
    """follower follows followee"""
    follower = models.ForeignKey(Author, related_name='following', on_delete=models.CASCADE)
    followee = models.ForeignKey(Author, related_name='followers', on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'followee')


class FriendRequest(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'), ('ACCEPTED', 'Accepted'), ('REJECTED', 'Rejected')]
    sender = models.ForeignKey(Author, related_name='sent_requests', on_delete=models.CASCADE)
    receiver = models.ForeignKey(Author, related_name='received_requests', on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('sender', 'receiver')