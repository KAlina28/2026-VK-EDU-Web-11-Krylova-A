import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker

from questions.models import Profile, Tag, Question, Answer, QuestionLike, AnswerLike

fake = Faker("ru_RU")


class Command(BaseCommand):
    help = "Наполняет базу тестовыми данными"

    def add_arguments(self, parser):
        parser.add_argument("ratio", type=int, help="Коэффициент заполнения")

    def handle(self, *args, **options):
        ratio = options["ratio"]

        self.stdout.write(f"Начинаем заполнение с ratio={ratio}")

        self.stdout.write("Создаём пользователей")
        users = []
        for i in range(ratio):
            users.append(
                User(
                    username=f"user_{i}_{fake.user_name()}",
                    email=fake.email(),
                    password="pbkdf2_sha256$720000$test$test",
                )
            )
        User.objects.bulk_create(users, ignore_conflicts=True)
        user_ids = list(User.objects.values_list("id", flat=True))
        self.stdout.write(f"  Пользователей в базе: {len(user_ids)}")

        self.stdout.write("Создаём профили")
        existing_profiles = set(Profile.objects.values_list("user_id", flat=True))
        profiles = []
        for uid in user_ids:
            if uid not in existing_profiles:
                profiles.append(
                    Profile(
                        user_id=uid,
                        rating=random.randint(-10, 100),
                    )
                )
        Profile.objects.bulk_create(profiles, ignore_conflicts=True)
        self.stdout.write(f"  Профилей создано: {len(profiles)}")

        self.stdout.write("Создаём теги")
        tags = []
        for i in range(ratio):
            word = fake.word() + str(i)
            tags.append(
                Tag(
                    name=word,
                    slug=word,
                )
            )
        Tag.objects.bulk_create(tags, ignore_conflicts=True)
        tag_ids = list(Tag.objects.values_list("id", flat=True))
        self.stdout.write(f"  Тегов в базе: {len(tag_ids)}")

        self.stdout.write("Создаём вопросы")
        questions_count = ratio * 10
        batch_size = 5000
        question_objects = []

        for i in range(questions_count):
            question_objects.append(
                Question(
                    title=fake.sentence(nb_words=8)[:256],
                    text=fake.text(max_nb_chars=300),
                    author_id=random.choice(user_ids),
                    rating=random.randint(-20, 100),
                )
            )
            if len(question_objects) >= batch_size:
                Question.objects.bulk_create(question_objects)
                question_objects = []

        if question_objects:
            Question.objects.bulk_create(question_objects)

        question_ids = list(Question.objects.values_list("id", flat=True))
        self.stdout.write(f"  Вопросов в базе: {len(question_ids)}")

        self.stdout.write("Привязываем теги к вопросам")
        ThroughModel = Question.tags.through
        question_tags = []
        for qid in question_ids:
            selected_tags = random.sample(
                tag_ids, min(random.randint(1, 3), len(tag_ids))
            )
            for tid in selected_tags:
                question_tags.append(ThroughModel(question_id=qid, tag_id=tid))

            if len(question_tags) >= batch_size:
                ThroughModel.objects.bulk_create(question_tags, ignore_conflicts=True)
                question_tags = []

        if question_tags:
            ThroughModel.objects.bulk_create(question_tags, ignore_conflicts=True)
        self.stdout.write("  Теги привязаны.")

        self.stdout.write("Создаём ответы")
        answers_count = ratio * 100
        answer_objects = []

        for i in range(answers_count):
            answer_objects.append(
                Answer(
                    question_id=random.choice(question_ids),
                    author_id=random.choice(user_ids),
                    text=fake.text(max_nb_chars=200),
                    is_correct=(random.random() < 0.05),
                    rating=random.randint(-10, 50),
                )
            )
            if len(answer_objects) >= batch_size:
                Answer.objects.bulk_create(answer_objects)
                answer_objects = []

        if answer_objects:
            Answer.objects.bulk_create(answer_objects)

        answer_ids = list(Answer.objects.values_list("id", flat=True))
        self.stdout.write(f"  Ответов в базе: {len(answer_ids)}")

        self.stdout.write("Создаём лайки вопросов")
        likes_count = ratio * 200
        q_likes_half = likes_count // 2

        question_likes = set()
        question_like_objects = []

        attempts = 0
        while len(question_like_objects) < q_likes_half and attempts < q_likes_half * 3:
            attempts += 1
            uid = random.choice(user_ids)
            qid = random.choice(question_ids)
            key = (uid, qid)
            if key not in question_likes:
                question_likes.add(key)
                question_like_objects.append(
                    QuestionLike(
                        user_id=uid,
                        question_id=qid,
                        value=random.choice([1, -1]),
                    )
                )
                if len(question_like_objects) >= batch_size:
                    QuestionLike.objects.bulk_create(
                        question_like_objects, ignore_conflicts=True
                    )
                    question_like_objects = []

        if question_like_objects:
            QuestionLike.objects.bulk_create(
                question_like_objects, ignore_conflicts=True
            )
        self.stdout.write(f"  Лайков вопросов создано: {len(question_likes)}")

        self.stdout.write("Создаём лайки ответов")
        a_likes_half = likes_count // 2

        answer_likes = set()
        answer_like_objects = []

        attempts = 0
        while len(answer_like_objects) < a_likes_half and attempts < a_likes_half * 3:
            attempts += 1
            uid = random.choice(user_ids)
            aid = random.choice(answer_ids)
            key = (uid, aid)
            if key not in answer_likes:
                answer_likes.add(key)
                answer_like_objects.append(
                    AnswerLike(
                        user_id=uid,
                        answer_id=aid,
                        value=random.choice([1, -1]),
                    )
                )
                if len(answer_like_objects) >= batch_size:
                    AnswerLike.objects.bulk_create(
                        answer_like_objects, ignore_conflicts=True
                    )
                    answer_like_objects = []

        if answer_like_objects:
            AnswerLike.objects.bulk_create(answer_like_objects, ignore_conflicts=True)
        self.stdout.write(f"  Лайков ответов создано: {len(answer_likes)}")

        self.stdout.write(self.style.SUCCESS("Готово!"))
