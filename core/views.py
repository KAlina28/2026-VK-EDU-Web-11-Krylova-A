from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from questions.models import Tag

from .forms import LoginForm, SignUpForm, ProfileForm


def get_base_context():
    return {
        "popular_tags": Tag.objects.all()[:20],
        "best_members": [],
    }


def login_view(request):
    next_url = request.GET.get("next", request.POST.get("next", ""))

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            login(request, form.user)

            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)
            return redirect(reverse("questions:index"))
    else:
        form = LoginForm()

    context = get_base_context()
    context.update(
        {
            "form": form,
            "next": next_url,
        }
    )
    return render(request, "core/login.html", context)


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect(reverse("questions:index"))
    else:
        form = SignUpForm()

    context = get_base_context()
    context["form"] = form
    return render(request, "core/signup.html", context)


def logout_view(request):
    next_url = request.POST.get("next", request.META.get("HTTP_REFERER", "/"))

    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}
    ):
        next_url = "/"

    logout(request)
    return redirect(next_url)


@login_required(login_url="/login/")
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect(reverse("core:profile"))
    else:
        form = ProfileForm(instance=request.user)

    context = get_base_context()
    context["form"] = form
    return render(request, "core/profile.html", context)
