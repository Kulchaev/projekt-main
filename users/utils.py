import random
import string
from django.core.mail import send_mail
from django.conf import settings

def generate_code(length=6):
    """Генерирует случайный код заданной длины"""
    return ''.join(random.choices(string.digits, k=length))

def send_code(email, code):
    """Отправляет код подтверждения на email"""
    subject = 'Код подтверждения для входа'
    message = f'Ваш код подтверждения: {code}'
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email])