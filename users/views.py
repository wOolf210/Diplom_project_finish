from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from .forms import UserRegisterForm, UserLoginForm

User = get_user_model()

# --- Регистрация ---
def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.is_active = False  # пользователь неактивен до подтверждения почты
            user.save()

            # Отправка письма подтверждения
            current_site = get_current_site(request)
            subject = 'Подтверждение регистрации на сайте Cyber Shop'
            message = render_to_string('users/email_confirmation.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            send_mail(subject, message, None, [user.email])

            messages.info(request, 'Проверьте вашу почту для подтверждения регистрации.')
            return redirect('users:login')
    else:
        form = UserRegisterForm()

    return render(request, 'users/register.html', {'form': form})


# --- Вход ---
def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Получаем пользователя вручную, чтобы проверять is_active до authenticate
            try:
                user_obj = User.objects.get(username=username)
            except User.DoesNotExist:
                user_obj = None

            if user_obj and not user_obj.is_active:
                messages.warning(request, 'Пожалуйста, подтвердите вашу почту перед входом.')
                return redirect('users:login')

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.username}!')
                return redirect('home')  # редирект после успешного входа
            else:
                messages.error(request, 'Неверное имя пользователя или пароль.')
    else:
        form = UserLoginForm()

    return render(request, 'users/login.html', {'form': form})


# --- Выход ---
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('catalog:product_list')


# --- Активация аккаунта ---
def activate_view(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Ваш аккаунт подтверждён! Теперь вы можете войти.')
        return redirect('users:login')
    else:
        messages.error(request, 'Ссылка недействительна или устарела.')
        return redirect('users:register')
