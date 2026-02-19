from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from authors.models import Follow
from authors.utils import are_friends
from .models import Entry
from .forms import EntryForm

@login_required
def stream(request):
    me = request.user.author
    following_ids = Follow.objects.filter(follower=me).values_list('followee_id', flat=True)
    friend_ids = set(
        Follow.objects.filter(follower=me, followee__in=following_ids).values_list('followee_id', flat=True)
    ) & set(following_ids)

    # PUBLIC entries from followed authors
    entries = Entry.objects.filter(
        author_id__in=following_ids
    ).exclude(visibility='DELETED').filter(
        # PUBLIC always shown; FRIENDS only if friends; UNLISTED excluded from stream
        visibility__in=['PUBLIC']
    ) | Entry.objects.filter(
        author_id__in=friend_ids,
        visibility='FRIENDS'
    )

    entries = entries.select_related('author').order_by('-published')
    return render(request, 'entries/stream.html', {'entries': entries, 'me': me})


@login_required
def entry_create(request):
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.author = request.user.author
            entry.save()
            return redirect('entries:stream')
    else:
        form = EntryForm()
    return render(request, 'entries/create.html', {'form': form})


@login_required
def entry_detail(request, serial):
    entry = get_object_or_404(Entry, serial=serial)
    me = request.user.author

    if entry.visibility == 'DELETED':
        raise PermissionDenied
    if entry.visibility == 'FRIENDS' and entry.author != me:
        if not are_friends(me, entry.author):
            raise PermissionDenied
    if entry.visibility == 'UNLISTED' and entry.author != me:
        if not are_friends(me, entry.author):
            raise PermissionDenied

    return render(request, 'entries/detail.html', {'entry': entry, 'me': me})


@login_required
def entry_edit(request, serial):
    entry = get_object_or_404(Entry, serial=serial)
    if entry.author != request.user.author:
        raise PermissionDenied
    if request.method == 'POST':
        form = EntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            return redirect('entries:detail', serial=serial)
    else:
        form = EntryForm(instance=entry)
    return render(request, 'entries/create.html', {'form': form, 'editing': True})


@login_required
def entry_delete(request, serial):
    entry = get_object_or_404(Entry, serial=serial)
    if entry.author != request.user.author:
        raise PermissionDenied
    if request.method == 'POST':
        entry.visibility = 'DELETED'
        entry.save()
    return redirect('entries:stream')