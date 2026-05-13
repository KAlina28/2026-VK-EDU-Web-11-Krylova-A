from django.shortcuts import render

from questions.models import Tag


def get_base_context():
    return {
        "popular_tags": Tag.objects.all()[:20],
        "best_members": [],
    }


def login_view(request):
    context = get_base_context()
    context["is_authenticated_layout"] = False
    return render(request, "core/login.html", context)


def signup(request):
    context = get_base_context()
    context["is_authenticated_layout"] = False
    return render(request, "core/signup.html", context)


def profile(request):
    context = get_base_context()
    context["is_authenticated_layout"] = True
    return render(request, "core/profile.html", context)
