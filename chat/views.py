from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def chat_view(request):
    """Страница чата"""
    return render(request, 'chat.html')