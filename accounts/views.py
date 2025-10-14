from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User
from django.core.mail import EmailMessage
from .forms import RegisterForm
from .models import Profile

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.is_active = False  # пока не подтвердит email
            user.save()
            Profile.objects.create(user=user)

            current_site = get_current_site(request)
            mail_subject = "Подтверждение регистрации на CyberShop"
            message = render_to_string("accounts/email_confirmation.html", {
                "user": user,
                "domain": current_site.domain,
                "uid": urlsafe_base64_encode(force_bytes(user.pk)),
                "token": default_token_generator.make_token(user),
            })
            email = EmailMessage(mail_subject, message, to=[user.email])
            email.send()

            messages.success(request, "На вашу почту отправлено письмо для подтверждения.")
            return redirect("accounts:login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


def activate_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        user.profile.email_confirmed = True
        user.profile.save()
        messages.success(request, "Email успешно подтвержден! Теперь вы можете войти.")
        return redirect("accounts:login")
    else:
        messages.error(request, "Ссылка недействительна или устарела.")
        return redirect("accounts:register")


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Вы вошли как {username}")
            return redirect('home')  # поменяй на главную страницу
        else:
            messages.error(request, "Неверное имя пользователя или пароль")
    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect("accounts:login")
