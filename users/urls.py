from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('email/login/', views.email_login_view, name='email_login'),  # <-- Добавь эту строку
    path('email/verify/', views.code_verify_view, name='code_verify'),  # <-- Добавь эту строку
    path('password/reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password/reset/confirm/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
]