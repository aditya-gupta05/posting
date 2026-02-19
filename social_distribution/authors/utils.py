# authors/utils.py
from .models import Follow, Author

def are_friends(author_a, author_b):
    return (
            Follow.objects.filter(follower=author_a, followee=author_b).exists() and
            Follow.objects.filter(follower=author_b, followee=author_a).exists()
    )

def get_friends(author):
    following_ids = Follow.objects.filter(follower=author).values_list('followee_id', flat=True)
    follower_ids = Follow.objects.filter(followee=author).values_list('follower_id', flat=True)
    friend_ids = set(following_ids) & set(follower_ids)
    return Author.objects.filter(id__in=friend_ids)