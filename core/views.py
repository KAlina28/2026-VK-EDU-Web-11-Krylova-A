from django.shortcuts import render
from application.mock_data import TAGS, BEST_MEMBERS


def get_base_context():
    return {
        "popular_tags": TAGS,
        "best_members": BEST_MEMBERS,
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
