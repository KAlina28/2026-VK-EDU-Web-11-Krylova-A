from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from questions.models import Profile


MAX_AVATAR_SIZE_MB = 5
ALLOWED_AVATAR_EXTENSIONS = [".jpg", ".jpeg", ".png", ".gif", ".webp"]


class LoginForm(forms.Form):
    username = forms.CharField(
        label="Логин",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Введите логин"}
        ),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Введите пароль"}
        ),
    )

    def __init__(self, *args, **kwargs):
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")

        if username and password:
            self.user = authenticate(username=username, password=password)
            if self.user is None:
                raise forms.ValidationError("Неверный логин или пароль.")

        return cleaned_data


class SignUpForm(forms.ModelForm):
    username = forms.CharField(
        label="Логин",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Придумайте логин"}
        ),
    )
    first_name = forms.CharField(
        label="Имя",
        required=False,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Введите имя"}
        ),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "Введите email"}
        ),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Придумайте пароль"}
        ),
    )
    password_confirm = forms.CharField(
        label="Повторите пароль",
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Повторите пароль"}
        ),
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name")

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            self.add_error("password_confirm", "Пароли не совпадают.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            Profile.objects.create(user=user)
        return user


class ProfileForm(forms.ModelForm):
    username = forms.CharField(
        label="Никнейм",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    avatar = forms.ImageField(
        label="Аватар",
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": "form-control"}),
        help_text=f"Допустимые форматы: {', '.join(ALLOWED_AVATAR_EXTENSIONS)}. Максимум {MAX_AVATAR_SIZE_MB} МБ.",
    )

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username=username).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                "Пользователь с таким никнеймом уже существует."
            )
        return username

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Пользователь с таким email уже существует.")
        return email

    def clean_avatar(self):
        import os as _os

        avatar = self.cleaned_data.get("avatar")
        if not avatar:
            return avatar

        ext = _os.path.splitext(avatar.name)[1].lower()
        if ext not in ALLOWED_AVATAR_EXTENSIONS:
            raise forms.ValidationError(
                f"Недопустимый формат файла. Разрешены: {', '.join(ALLOWED_AVATAR_EXTENSIONS)}."
            )

        max_size = MAX_AVATAR_SIZE_MB * 1024 * 1024
        if avatar.size > max_size:
            raise forms.ValidationError(
                f"Файл слишком большой. Максимум {MAX_AVATAR_SIZE_MB} МБ."
            )

        return avatar

    def save(self, commit=True):
        user = super().save(commit=commit)

        avatar = self.cleaned_data.get("avatar")
        if avatar:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.avatar = avatar
            profile.save()

        return user
