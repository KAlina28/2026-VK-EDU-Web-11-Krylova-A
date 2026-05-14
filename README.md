# 2026-VK-EDU-Web-11-Krylova-A

## AskMe

Учебный проект сервиса вопросов и ответов на Django.

В рамках:
- **ДЗ1** была подготовлена статическая верстка, она сохранена в папке `public/`;
- **ДЗ2** проект был перенесён на Django: добавлены views, маршрутизация, шаблоны, статика и пагинация;
- **ДЗ3** были реализованы модели базы данных, PostgreSQL, django-admin, команда заполнения БД тестовыми данными и отображение данных из базы.
- **ДЗ4** подключена встроенная система авторизации Django, реализована регистрация (с созданием профиля), валидация паролей, формы входа/профиля, а также добавление вопросов и ответов через `ModelForm`.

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
### 3. Поднять PostgreSQL
Например, через Docker:
```bash
docker run --name askme_postgres \
  --platform linux/arm64 \
  -e POSTGRES_DB=askme \
  -e POSTGRES_USER=askme_user \
  -e POSTGRES_PASSWORD=askme_password \
  -p 5432:5432 \
  -d postgres:15
```
### 4. Настроить .env.local
Создать файл .env.local по примеру .env.example.
Пример:

```env
DEBUG=True
SECRET_KEY=django-insecure-local-secret-key-change-me
ALLOWED_HOSTS=127.0.0.1,localhost

DB_ENGINE=django.db.backends.postgresql
DB_NAME=askme
DB_USER=askme_user
DB_PASSWORD=askme_password
DB_HOST=localhost
DB_PORT=5432
```
### 5. Применить миграции
```bash

python3 manage.py migrate
```
### 6. Создать суперпользователя
```bash
python3 manage.py createsuperuser
```
### 7. Запустить сервер
```bash
python3 manage.py runserver
```
После этого проект будет доступен по адресу:
http://127.0.0.1:8000/

## Запуск через Docker Compose
### 1. Настроить .env.docker
Создать файл .env.docker по примеру .env.example.

Пример:
```env
DEBUG=True
SECRET_KEY=django-insecure-docker-secret-key-change-me
ALLOWED_HOSTS=127.0.0.1,localhost

DB_ENGINE=django.db.backends.postgresql
DB_NAME=askme
DB_USER=askme_user
DB_PASSWORD=askme_password
DB_HOST=db
DB_PORT=5432
```
### 2. Запустить проект
```bash
docker compose up --build
```
### 3. Применить миграции внутри контейнера
Если нужно:
```bash
docker compose exec web python manage.py migrate
```
### 4. Создать суперпользователя внутри контейнера
```bash
docker compose exec web python manage.py createsuperuser
```
После этого проект будет доступен по адресу:
http://127.0.0.1:8000/

### 5. Остановить контейнеры
```bash
docker compose down
```
## Заполнение базы тестовыми данными
Для заполнения базы используется management command:
```bash
python3 manage.py fill_db <ratio>
```
Пример:
```bash
python3 manage.py fill_db 10
```
Будет создано:

- пользователей - ratio
- тегов — ratio
- вопросов — ratio * 10
- ответов — ratio * 100
- лайков — ratio * 200
  
## Административная панель
Админка доступна по адресу:
http://127.0.0.1:8000/admin/

Для входа необходимо создать суперпользователя командой:
```bash
python3 manage.py createsuperuser
```
В административной панели зарегистрированы:

- профили пользователей;
- теги;
- вопросы;
- ответы;
- лайки вопросов;
- лайки ответов.
  
## Основные маршруты
- / — список новых вопросов
- /hot/ — список лучших вопросов
- /tag/<tag>/ — список вопросов по тегу
- /question/<id>/ — страница одного вопроса
- /ask/ — форма создания вопроса
- /login/ — форма входа
- /signup/ — форма регистрации
- /profile/ — форма редактирования профиля
- /admin/ — административная панель Django

Примеры:

- http://127.0.0.1:8000/
- http://127.0.0.1:8000/hot/
- http://127.0.0.1:8000/tag/выпечка/
- http://127.0.0.1:8000/question/1/
- http://127.0.0.1:8000/ask/
- http://127.0.0.1:8000/login/
- http://127.0.0.1:8000/signup/
- http://127.0.0.1:8000/profile/
- http://127.0.0.1:8000/admin/


## Структура проекта
- application/ — настройки Django-проекта
- core/ — функциональность профиля, входа и регистрации
- questions/ — модели и страницы вопросов, ответов, тегов и лайков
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