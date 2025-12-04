from django.shortcuts import render
from django.contrib.auth.decorators import login_required

def home(request):
    """Главная страница"""
    return render(request, 'events/home.html')

@login_required
def chat(request):
    """Страница чата"""
    return render(request, 'chat.html')

@login_required
def profile_view(request):
    """Страница профиля"""
    return render(request, 'users/profile.html')