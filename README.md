# 2026-VK-EDU-Web-11-Krylova-A

## AskMe

Учебный проект сервиса вопросов и ответов на Django.

В рамках ДЗ1 была подготовлена статическая верстка, она сохранена в папке `public/` как архив.
В рамках ДЗ2 проект перенесён на Django: настроены view, маршрутизация, шаблоны, статика и пагинация.

---

## Локальный запуск

### 1. Создать и активировать виртуальное окружение
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Установить зависимости
```bash
pip install -r requirements.txt
```

### 3. Применить миграции
```bash
python3 manage.py migrate
```

### 4. Запустить сервер разработки
```bash
python3 manage.py runserver
```
После этого проект будет доступен по адресу:
http://127.0.0.1:8000/

## Запуск через Docker Compose
### 1. Собрать и запустить контейнеры
```bash
docker compose up --build
```
После этого проект будет доступен по адресу:
http://127.0.0.1:8000/

### 2. Остановить контейнеры
```bash
docker compose down
```

## Основные маршруты
- / — список новых вопросов
- /hot/ — список лучших вопросов
- /tag/<slug>/ — список вопросов по тегу
- /question/<id>/ — страница одного вопроса
- /ask/ — форма создания вопроса
- /login/ — форма входа
- /signup/ — форма регистрации
- /profile/ — форма редактирования профиля

## Примеры:
- http://127.0.0.1:8000/
- http://127.0.0.1:8000/hot/
- http://127.0.0.1:8000/tag/vypechka/
- http://127.0.0.1:8000/question/1/
- http://127.0.0.1:8000/ask/
- http://127.0.0.1:8000/login/
- http://127.0.0.1:8000/signup/
- http://127.0.0.1:8000/profile/


## Структура проекта
- application/ — настройки Django-проекта
- core/ — страницы входа, регистрации и профиля
- questions/ — страницы вопросов
- templates/ — общие шаблоны и include-файлы
- static/ — общая статика проекта
- media/ — загружаемые файлы
- public/ — архив статической верстки из ДЗ1


## АРХИВ ДЗ 1: Как открыть проект

Вариант 1:
- открыть файл `public/index.html` в браузере

Вариант 2:
- запустить локальный сервер:
  ```bash
  python3 -m http.server 8000

- затем открыть:
http://localhost:8000/public/index.html

## Описание: 
Страницы
- public/base.html - базовый layout
- public/index.html - список вопросов
- public/question.html - страница вопроса
- public/ask.html - форма добавления вопроса
- public/login.html - форма входа
- public/signup.html - форма регистрации
- public/profile.html - настройки профиля

Статика
- public/static/css/ — Bootstrap и пользовательские стили
- public/static/js/ — Bootstrap JS и пользовательский JS
- public/static/img/ — изображения, аватарки, favicon