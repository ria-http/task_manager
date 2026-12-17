from django.contrib.auth import login, logout as django_logout
from django.contrib.auth.views import RedirectURLMixin
from django.shortcuts import redirect, render
from django.views import View
from django.views.decorators.http import require_POST

from .forms import LoginForm, RegistrationForm


class RegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect("task-list")
        return render(request, "users/register.html", {"form": RegistrationForm()})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect("task-list")

        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("task-list")

        return render(request, "users/register.html", {"form": form})


class LoginView(RedirectURLMixin, View):
    next_page = "task-list"
    redirect_field_name = "next"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("task-list")

        form = LoginForm(request=request)
        return render(request, "users/login.html", {"form": form})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect("task-list")

        form = LoginForm(request=request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            redirect_to = self.get_redirect_url()
            return redirect(redirect_to or "task-list")

        return render(request, "users/login.html", {"form": form})


@require_POST
def logout(request):
    django_logout(request)
    return redirect("login")
