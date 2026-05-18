from django.contrib import admin

from .models import Profile, Tag, Question, Answer, QuestionLike, AnswerLike


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "rating")
    search_fields = ("user__username", "user__email")
    list_filter = ("rating",)
    raw_id_fields = ("user",)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    raw_id_fields = ("author",)
    fields = ("author", "text", "is_correct", "rating", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "author", "rating", "created_at")
    search_fields = ("title", "text", "author__username")
    list_filter = ("created_at", "tags")
    raw_id_fields = ("author",)
    filter_horizontal = ("tags",)
    inlines = [AnswerInline]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("author")
            .prefetch_related("tags")
        )


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "short_text",
        "question",
        "author",
        "is_correct",
        "rating",
        "created_at",
    )
    search_fields = ("text", "question__title", "author__username")
    list_filter = ("is_correct", "created_at")
    raw_id_fields = ("question", "author")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("question", "author")

    @admin.display(description="Текст")
    def short_text(self, obj):
        return obj.text[:60]


@admin.register(QuestionLike)
class QuestionLikeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "question", "value")
    search_fields = ("user__username", "question__title")
    list_filter = ("value",)
    raw_id_fields = ("user", "question")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user", "question")


@admin.register(AnswerLike)
class AnswerLikeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "answer", "value")
    search_fields = ("user__username", "answer__text")
    list_filter = ("value",)
    raw_id_fields = ("user", "answer")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user", "answer")


admin.site.site_header = "Администрирование AskMe"
admin.site.site_title = "AskMe Admin"
admin.site.index_title = "Управление данными"
