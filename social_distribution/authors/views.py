
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Author, Follow
from .utils import are_friends
from .forms import AuthorProfileForm
from entries.models import Entry

@login_required
def author_search(request):
    query = request.GET.get('q', '')
    authors = Author.objects.none()
    if query:
        authors = Author.objects.filter(
            Q(display_name__icontains=query)
        ).exclude(user=request.user)
    return render(request, 'authors/search.html', {'authors': authors, 'query': query})


@login_required
def my_profile(request):
    me = request.user.author
    entries = Entry.objects.filter(author=me).exclude(visibility='DELETED').order_by('-published')
    return render(request, 'authors/my_profile.html', {'author': me, 'entries': entries})


@login_required
def author_profile(request, serial):
    author = get_object_or_404(Author, serial=serial)
    me = request.user.author
    is_friend = are_friends(me, author)
    is_following = Follow.objects.filter(follower=me, followee=author).exists()

    visible = ['PUBLIC']
    if is_friend or author == me:
        visible += ['FRIENDS', 'UNLISTED']

    entries = Entry.objects.filter(
        author=author, visibility__in=visible
    ).order_by('-published')

    return render(request, 'authors/profile.html', {
        'author': author, 'entries': entries,
        'is_following': is_following, 'is_friend': is_friend,
        'is_own': author == me,
    })


@login_required
def edit_profile(request):
    me = request.user.author
    if request.method == 'POST':
        form = AuthorProfileForm(request.POST, instance=me)
        if form.is_valid():
            form.save()
            return redirect('authors:my_profile')
    else:
        form = AuthorProfileForm(instance=me)
    return render(request, 'authors/edit_profile.html', {'form': form})


@login_required
def toggle_follow(request, serial):
    author = get_object_or_404(Author, serial=serial)
    me = request.user.author
    if request.method == 'POST':
        follow, created = Follow.objects.get_or_create(follower=me, followee=author)
        if not created:
            follow.delete()
    return redirect('authors:profile', serial=serial)