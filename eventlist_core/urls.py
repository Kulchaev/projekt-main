from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    # Подключаем users.urls дважды:
    # 1. Без namespace для глобальных URL (register, login, logout, email_login).
    path('', include('users.urls')),
    # 2. С namespace='users' для специфичных URL (edit_profile, register).
    path('api/users/', include('users.urls', namespace='users')),
    path('chat/', views.chat, name='chat'),
    path('profile/', views.profile_view, name='profile_view'),  # <-- Добавь эту строку
    path('admin/', admin.site.urls),
    path('api/events/', include('events.urls', namespace='events')),
    path('api/friends/', include('friends.urls')),
    # django.contrib.auth.urls подключаем последним
    path('accounts/', include('django.contrib.auth.urls')),
    path('ws/chat/', views.chat, name='chat_ws'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
from users.views import email_login_view, code_verify_view

urlpatterns += [
    path('accounts/login/', email_login_view, name='login'),
    path('accounts/verify/', code_verify_view, name='code_verify'),
]