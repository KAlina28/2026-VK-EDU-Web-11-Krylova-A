from django import forms

from .models import Question, Answer, Tag


class QuestionForm(forms.ModelForm):
    tags = forms.CharField(
        label="Теги",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите теги через запятую",
            }
        ),
        help_text="До 3 тегов через запятую.",
    )

    class Meta:
        model = Question
        fields = ("title", "text")
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Заголовок вопроса",
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 8,
                    "placeholder": "Опишите проблему подробно",
                }
            ),
        }
        labels = {
            "title": "Заголовок",
            "text": "Текст вопроса",
        }

    def clean_tags(self):
        tags_str = self.cleaned_data.get("tags", "")
        tag_names = [t.strip() for t in tags_str.split(",") if t.strip()]

        if len(tag_names) > 3:
            raise forms.ValidationError("Можно указать не более 3 тегов.")

        return tag_names

    def save(self, author, commit=True):
        question = super().save(commit=False)
        question.author = author
        if commit:
            question.save()

            tag_names = self.cleaned_data.get("tags", [])
            for name in tag_names:
                tag, _ = Tag.objects.get_or_create(
                    name=name,
                    defaults={"slug": name},
                )
                question.tags.add(tag)

        return question


class AnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        fields = ("text",)
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                    "placeholder": "Введите текст ответа",
                }
            ),
        }
        labels = {
            "text": "Текст ответа",
        }

    def save(self, author, question, commit=True):
        answer = super().save(commit=False)
        answer.author = author
        answer.question = question
        if commit:
            answer.save()
        return answer
