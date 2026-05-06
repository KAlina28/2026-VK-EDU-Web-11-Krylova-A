from django.shortcuts import render
from .utils import paginate
from application.mock_data import TAGS, BEST_MEMBERS


QUESTIONS = []
for i in range(1, 101):
    QUESTIONS.append(
        {
            "id": i,
            "title": f"Кулинарный вопрос #{i}: как улучшить рецепт?",
            "text": f"Это текст вопроса номер {i}. Здесь подробно описана проблема, "
            f"связанная с приготовлением блюда.",
            "author": BEST_MEMBERS[i % len(BEST_MEMBERS)],
            "rating": 50 - i,
            "answers_count": (i * 3) % 15,
            "created_at": f"{(i % 28) + 1} мая 2026, {10 + i % 12}:{i % 60:02d}",
            "tags": [TAGS[i % len(TAGS)], TAGS[(i + 1) % len(TAGS)]],
            "vote": ["none", "like", "dislike"][i % 3],
        }
    )

ANSWERS = []
for i in range(1, 31):
    ANSWERS.append(
        {
            "id": i,
            "text": f"Это ответ номер {i}. Здесь описано решение проблемы из вопроса.",
            "author": BEST_MEMBERS[i % len(BEST_MEMBERS)],
            "rating": 30 - i,
            "created_at": f"{(i % 28) + 1} мая 2026, {14 + i % 8}:{i % 60:02d}",
            "is_correct": i == 2,
            "vote": ["none", "like", "dislike"][i % 3],
        }
    )


def get_base_context():
    return {
        "popular_tags": TAGS,
        "best_members": BEST_MEMBERS,
    }


def index(request):
    context = get_base_context()
    context["is_authenticated_layout"] = False
    context["page_obj"] = paginate(QUESTIONS, request, per_page=20)
    return render(request, "questions/index.html", context)


def hot(request):
    hot_questions = sorted(QUESTIONS, key=lambda q: q["rating"], reverse=True)
    context = get_base_context()
    context["is_authenticated_layout"] = False
    context["page_obj"] = paginate(hot_questions, request, per_page=20)
    return render(request, "questions/hot.html", context)


def tag(request, tag):
    tagged = [q for q in QUESTIONS if tag in [t["slug"] for t in q["tags"]]]
    context = get_base_context()
    context["is_authenticated_layout"] = False
    context["tag"] = tag
    context["page_obj"] = paginate(tagged, request, per_page=20)
    return render(request, "questions/tag.html", context)


def question(request, question_id):
    q = None
    for item in QUESTIONS:
        if item["id"] == question_id:
            q = item
            break
    if q is None:
        q = QUESTIONS[0]

    context = get_base_context()
    context["is_authenticated_layout"] = True
    context["question"] = q
    context["page_obj"] = paginate(ANSWERS, request, per_page=10)
    return render(request, "questions/question.html", context)


def ask(request):
    context = get_base_context()
    context["is_authenticated_layout"] = True
    return render(request, "questions/ask.html", context)
