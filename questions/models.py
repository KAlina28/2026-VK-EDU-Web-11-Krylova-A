from django.contrib.auth.models import User
from django.db import models
import uuid
import os


def avatar_upload_path(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    new_name = f"{uuid.uuid4().hex}{ext}"
    return os.path.join("avatars", new_name)


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(
        upload_to=avatar_upload_path,
        null=True,
        blank=True,
        verbose_name="Аватар",
    )
    rating = models.IntegerField(default=0, verbose_name="Рейтинг")

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return self.user.username


class Tag(models.Model):
    name = models.CharField(max_length=64, unique=True, verbose_name="Название")
    slug = models.SlugField(max_length=64, unique=True, verbose_name="Слаг")

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

    def __str__(self):
        return self.name


class QuestionManager(models.Manager):
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("author", "author__profile")
            .prefetch_related("tags")
        )

    def new_questions(self):
        return self.get_queryset().order_by("-created_at")

    def hot_questions(self):
        return self.get_queryset().order_by("-rating", "-created_at")

    def by_tag(self, tag_slug):
        return (
            self.get_queryset()
            .filter(tags__slug=tag_slug)
            .order_by("-rating", "-created_at")
        )


class Question(models.Model):
    title = models.CharField(max_length=256, verbose_name="Заголовок")
    text = models.TextField(verbose_name="Текст вопроса")
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="questions", verbose_name="Автор"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    rating = models.IntegerField(default=0, verbose_name="Рейтинг")
    tags = models.ManyToManyField(
        Tag, related_name="questions", blank=True, verbose_name="Теги"
    )

    objects = QuestionManager()

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("questions:question", args=[self.id])

    @property
    def total_answers(self):
        return self.answers.count()


class AnswerManager(models.Manager):
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("author", "author__profile", "question")
        )

    def for_question(self, question):
        return (
            self.get_queryset()
            .filter(question=question)
            .order_by("-rating", "-created_at")
        )


class Answer(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="answers",
        verbose_name="Вопрос",
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="answers", verbose_name="Автор"
    )
    text = models.TextField(verbose_name="Текст ответа")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_correct = models.BooleanField(default=False, verbose_name="Правильный ответ")
    rating = models.IntegerField(default=0, verbose_name="Рейтинг")

    objects = AnswerManager()

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
        ordering = ["-rating", "-created_at"]

    def __str__(self):
        return f'Ответ на "{self.question.title}"'


class QuestionLike(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="question_likes",
        verbose_name="Пользователь",
    )
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="likes", verbose_name="Вопрос"
    )
    value = models.SmallIntegerField(
        choices=[(1, "Like"), (-1, "Dislike")], verbose_name="Оценка"
    )

    class Meta:
        unique_together = ("user", "question")
        verbose_name = "Лайк вопроса"
        verbose_name_plural = "Лайки вопросов"

    def __str__(self):
        return f"{self.user} {'+' if self.value > 0 else '-'} {self.question.id}"


class AnswerLike(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="answer_likes",
        verbose_name="Пользователь",
    )
    answer = models.ForeignKey(
        Answer, on_delete=models.CASCADE, related_name="likes", verbose_name="Ответ"
    )
    value = models.SmallIntegerField(
        choices=[(1, "Like"), (-1, "Dislike")], verbose_name="Оценка"
    )

    class Meta:
        unique_together = ("user", "answer")
        verbose_name = "Лайк ответа"
        verbose_name_plural = "Лайки ответов"

    def __str__(self):
        return f"{self.user} {'+' if self.value > 0 else '-'} ответ {self.answer.id}"
