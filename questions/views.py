from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .models import Question, Answer, Tag
from .forms import QuestionForm, AnswerForm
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
    context["page_obj"] = page_obj
    return render(request, "questions/index.html", context)


def hot(request):
    questions = Question.objects.hot_questions()
    page_obj = paginate(questions, request, per_page=20)

    context = get_base_context()
    context["page_obj"] = page_obj
    return render(request, "questions/hot.html", context)


def tag(request, tag):
    tag_obj = get_object_or_404(Tag, slug=tag)
    questions = Question.objects.by_tag(tag)
    page_obj = paginate(questions, request, per_page=20)

    context = get_base_context()
    context.update(
        {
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

    if request.method == "POST" and request.user.is_authenticated:
        form = AnswerForm(request.POST)
        if form.is_valid():
            answer = form.save(author=request.user, question=question_obj)
            # Находим страницу, на которой окажется новый ответ
            all_answers = list(
                Answer.objects.for_question(question_obj).values_list("id", flat=True)
            )
            answer_index = list(all_answers).index(answer.id)
            page_number = answer_index // 30 + 1
            return redirect(
                reverse("questions:question", args=[question_id])
                + f"?page={page_number}#answer-{answer.id}"
            )
    else:
        form = AnswerForm()

    page_obj = paginate(answers, request, per_page=30)

    context = get_base_context()
    context.update(
        {
            "question": question_obj,
            "page_obj": page_obj,
            "form": form,
        }
    )
    return render(request, "questions/question.html", context)


@login_required(login_url="/login/")
def ask(request):
    if request.method == "POST":
        form = QuestionForm(request.POST)
        if form.is_valid():
            question_obj = form.save(author=request.user)
            return redirect(reverse("questions:question", args=[question_obj.id]))
    else:
        form = QuestionForm()

    context = get_base_context()
    context["form"] = form
    return render(request, "questions/ask.html", context)
