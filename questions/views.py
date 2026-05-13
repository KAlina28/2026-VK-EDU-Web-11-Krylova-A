from django.shortcuts import render, get_object_or_404

from .models import Question, Answer, Tag
from .utils import paginate


def get_base_context():
    return {
        "popular_tags": Tag.objects.all()[:20],
        "best_members": [],
    }


def index(request):
    questions = Question.objects.new_questions()
    page_obj = paginate(questions, request, per_page=20)

    context = get_base_context()
    context.update(
        {
            "is_authenticated_layout": False,
            "page_obj": page_obj,
        }
    )
    return render(request, "questions/index.html", context)


def hot(request):
    questions = Question.objects.hot_questions()
    page_obj = paginate(questions, request, per_page=20)

    context = get_base_context()
    context.update(
        {
            "is_authenticated_layout": False,
            "page_obj": page_obj,
        }
    )
    return render(request, "questions/hot.html", context)


def tag(request, tag):
    tag_obj = get_object_or_404(Tag, slug=tag)
    questions = Question.objects.by_tag(tag)
    page_obj = paginate(questions, request, per_page=20)

    context = get_base_context()
    context.update(
        {
            "is_authenticated_layout": False,
            "tag": tag_obj,
            "page_obj": page_obj,
        }
    )
    return render(request, "questions/tag.html", context)


def question(request, question_id):
    question_obj = get_object_or_404(
        Question.objects.select_related("author").prefetch_related("tags"),
        pk=question_id,
    )

    answers = Answer.objects.for_question(question_obj)
    page_obj = paginate(answers, request, per_page=30)

    context = get_base_context()
    context.update(
        {
            "is_authenticated_layout": True,
            "question": question_obj,
            "page_obj": page_obj,
        }
    )
    return render(request, "questions/question.html", context)


def ask(request):
    context = get_base_context()
    context["is_authenticated_layout"] = True
    return render(request, "questions/ask.html", context)
