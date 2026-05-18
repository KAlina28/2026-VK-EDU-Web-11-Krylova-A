import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker

from questions.models import Profile, Tag, Question, Answer, QuestionLike, AnswerLike

fake = Faker("ru_RU")

BATCH_SIZE = 5000


class Command(BaseCommand):
    help = "Наполняет базу тестовыми данными"

    def add_arguments(self, parser):
        parser.add_argument("ratio", type=int, help="Коэффициент заполнения")

    def handle(self, *args, **options):
        ratio = options["ratio"]
        self.stdout.write(f"Начинаем заполнение с ratio={ratio}")

        self.stdout.write("Создаём пользователей")
        users = [
            User(
                username=f"user_{i}_{fake.user_name()}",
                email=fake.email(),
                password="pbkdf2_sha256$720000$test$test",
            )
            for i in range(ratio)
        ]
        User.objects.bulk_create(users, ignore_conflicts=True, batch_size=BATCH_SIZE)
        user_ids = list(User.objects.values_list("id", flat=True))
        self.stdout.write(f"  Пользователей в базе: {len(user_ids)}")

        self.stdout.write("Создаём профили")
        existing_profiles = set(Profile.objects.values_list("user_id", flat=True))
        profiles = [
            Profile(user_id=uid, rating=random.randint(-10, 100))
            for uid in user_ids
            if uid not in existing_profiles
        ]
        Profile.objects.bulk_create(
            profiles, ignore_conflicts=True, batch_size=BATCH_SIZE
        )
        self.stdout.write(f"  Профилей создано: {len(profiles)}")

        self.stdout.write("Создаём теги")
        tags = [
            Tag(name=f"{fake.word()}{i}", slug=f"{fake.word()}{i}")
            for i in range(ratio)
        ]
        Tag.objects.bulk_create(tags, ignore_conflicts=True, batch_size=BATCH_SIZE)
        tag_ids = list(Tag.objects.values_list("id", flat=True))
        self.stdout.write(f"  Тегов в базе: {len(tag_ids)}")

        self.stdout.write("Создаём вопросы")
        questions_count = ratio * 10
        questions = [
            Question(
                title=fake.sentence(nb_words=8)[:256],
                text=fake.text(max_nb_chars=300),
                author_id=random.choice(user_ids),
                rating=random.randint(-20, 100),
            )
            for _ in range(questions_count)
        ]
        Question.objects.bulk_create(questions, batch_size=BATCH_SIZE)
        question_ids = list(Question.objects.values_list("id", flat=True))
        self.stdout.write(f"  Вопросов в базе: {len(question_ids)}")

        self.stdout.write("Привязываем теги к вопросам")
        ThroughModel = Question.tags.through
        question_tags = []
        for qid in question_ids:
            selected_tags = random.sample(
                tag_ids, min(random.randint(1, 3), len(tag_ids))
            )
            question_tags.extend(
                ThroughModel(question_id=qid, tag_id=tid) for tid in selected_tags
            )
        ThroughModel.objects.bulk_create(
            question_tags, ignore_conflicts=True, batch_size=BATCH_SIZE
        )
        self.stdout.write(f"  Связей вопрос-тег: {len(question_tags)}")

        self.stdout.write("Создаём ответы")
        answers_count = ratio * 100
        answers = [
            Answer(
                question_id=random.choice(question_ids),
                author_id=random.choice(user_ids),
                text=fake.text(max_nb_chars=200),
                is_correct=(random.random() < 0.05),
                rating=random.randint(-10, 50),
            )
            for _ in range(answers_count)
        ]
        Answer.objects.bulk_create(answers, batch_size=BATCH_SIZE)
        answer_ids = list(Answer.objects.values_list("id", flat=True))
        self.stdout.write(f"  Ответов в базе: {len(answer_ids)}")

        self.stdout.write("Создаём лайки вопросов")
        likes_count = ratio * 200
        q_likes_half = likes_count // 2

        q_pairs = set()
        while len(q_pairs) < q_likes_half:
            q_pairs.add((random.choice(user_ids), random.choice(question_ids)))

        question_likes = [
            QuestionLike(user_id=uid, question_id=qid, value=random.choice([1, -1]))
            for uid, qid in q_pairs
        ]
        QuestionLike.objects.bulk_create(
            question_likes, ignore_conflicts=True, batch_size=BATCH_SIZE
        )
        self.stdout.write(f"  Лайков вопросов: {len(question_likes)}")

        self.stdout.write("Создаём лайки ответов")
        a_likes_half = likes_count // 2

        a_pairs = set()
        while len(a_pairs) < a_likes_half:
            a_pairs.add((random.choice(user_ids), random.choice(answer_ids)))

        answer_likes = [
            AnswerLike(user_id=uid, answer_id=aid, value=random.choice([1, -1]))
            for uid, aid in a_pairs
        ]
        AnswerLike.objects.bulk_create(
            answer_likes, ignore_conflicts=True, batch_size=BATCH_SIZE
        )
        self.stdout.write(f"  Лайков ответов: {len(answer_likes)}")

        self.stdout.write(self.style.SUCCESS("Готово!"))
