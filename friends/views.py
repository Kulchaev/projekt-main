from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Friendship

User = get_user_model()

@login_required
def search_friends_view(request):
    """
    Страница поиска друзей.
    """
    query = request.GET.get('q')
    users = []
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        ).exclude(id=request.user.id)
    return render(request, 'friends/search.html', {'users': users, 'query': query})

@login_required
def send_friend_request_view(request, user_id):
    """
    Отправка запроса на дружбу.
    """
    to_user = get_object_or_404(User, id=user_id)
    if to_user != request.user:
        Friendship.objects.get_or_create(
            from_user=request.user,
            to_user=to_user,
            defaults={'accepted': False}
        )
    return redirect('friends:search')

@login_required
def accept_friend_request_view(request, request_id):
    """
    Принятие запроса на дружбу.
    """
    friendship = get_object_or_404(Friendship, id=request_id, to_user=request.user, accepted=False)
    friendship.accepted = True
    friendship.save()
    return redirect('friends:list')

@login_required
def decline_friend_request_view(request, request_id):
    """
    Отклонение запроса на дружбу.
    """
    friendship = get_object_or_404(Friendship, id=request_id, to_user=request.user, accepted=False)
    friendship.delete()
    return redirect('friends:list')

@login_required
def remove_friend_view(request, user_id):
    """
    Удаление друга.
    """
    friend = get_object_or_404(User, id=user_id)
    Friendship.objects.filter(
        (Q(from_user=request.user) & Q(to_user=friend)) |
        (Q(from_user=friend) & Q(to_user=request.user))
    ).delete()
    return redirect('friends:list')

@login_required
def friends_list_view(request):
    """
    Страница списка друзей.
    """
    # Получаем принятые запросы
    friendships = Friendship.objects.filter(
        (Q(from_user=request.user) | Q(to_user=request.user)) & Q(accepted=True)
    )
    friends = []
    for friendship in friendships:
        if friendship.from_user == request.user:
            friends.append(friendship.to_user)
        else:
            friends.append(friendship.from_user)
    return render(request, 'friends/list.html', {'friends': friends})

@login_required
def friend_requests_view(request):
    """
    Страница запросов на дружбу.
    """
    requests = Friendship.objects.filter(to_user=request.user, accepted=False)
    return render(request, 'friends/requests.html', {'requests': requests})