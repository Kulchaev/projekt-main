from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from .forms import CustomUserCreationForm, EmailForm, CodeForm
from .models import User

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})

class CustomPasswordResetView(PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject.txt'
    success_url = '/accounts/password/reset/done/'

    def form_valid(self, form):
        # Отправляем код подтверждения на email
        email = form.cleaned_data['email']
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return self.form_invalid(form)

        # Генерируем код подтверждения
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        # Отправляем письмо с кодом
        current_site = get_current_site(self.request)
        context = {
            'user': user,
            'domain': current_site.domain,
            'uid': uid,
            'token': token,
        }
        subject = render_to_string(self.subject_template_name).strip()
        message = render_to_string(self.email_template_name, context)
        send_mail(subject, message, None, [email])
        return super().form_valid(form)

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'users/password_reset_confirm.html'
    success_url = '/accounts/login/'

def edit_profile_view(request):
    """Страница редактирования профиля"""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile_view')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'users/profile_edit.html', {'form': form})

# --- НОВЫЕ ВЬЮХИ ДЛЯ ВХОДА ПО EMAIL ---

def email_login_view(request):
    if request.method == 'POST':
        form = EmailForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # Здесь должна быть логика отправки кода
            # Пока просто перенаправляем на ввод кода
            request.session['email'] = email
            return redirect('users:code_verify')
    else:
        form = EmailForm()
    return render(request, 'users/email_login.html', {'form': form})

def code_verify_view(request):
    email = request.session.get('email')
    if not email:
        return redirect('users:email_login')

    if request.method == 'POST':
        form = CodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            # Здесь должна быть логика проверки кода
            # Пока просто логиним пользователя
            try:
                user = User.objects.get(email=email)
                login(request, user)
                del request.session['email']
                return redirect('home')
            except User.DoesNotExist:
                # Если пользователя нет — регистрируем
                username = email.split('@')[0]
                password = User.objects.make_random_password()
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )
                login(request, user)
                del request.session['email']
                return redirect('home')
    else:
        form = CodeForm()
    return render(request, 'users/code_verify.html', {'form': form, 'email': email})