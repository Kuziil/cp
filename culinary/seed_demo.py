"""Тестовое наполнение. Запуск из culinary: python seed_demo.py.

Повторный запуск добавляет недостающие записи и подтверждает demo_chef.
demo_pending_chef создаётся без подтверждения, его статус меняется через админку.
Пароль новых тестовых пользователей: CulinaryDemo2026!
"""

import os

import django


def seed_feedback():
    """Добавляет примеры обращений после подключения Django через setup()."""
    from recipes.models import Feedback

    feedback_data = [
        {
            "name": "Мария Соколова",
            "email": "maria.demo@example.com",
            "subject": "Уточнение времени приготовления супа",
            "text": "В рецепте овощного супа указано 35 минут.\nЭто общее время вместе с нарезкой овощей или только время варки?",
        },
        {
            "name": "Алексей Петров",
            "email": "alexey.demo@example.com",
            "subject": "Предложение добавить постные блюда",
            "text": "Пользуюсь подборкой рецептов для ужина. Было бы удобно добавить категорию «Постные блюда».\nСпасибо за сайт!",
        },
        {
            "name": "Елена Иванова",
            "email": "elena.demo@example.com",
            "subject": "Отзыв о запечённых яблоках",
            "text": "Приготовила яблоки по вашему рецепту. Всё получилось с первого раза.\nДобавила немного изюма, семье понравилось.",
        },
        {
            "name": "Дмитрий Орлов",
            "email": "dmitry.demo@example.com",
            "subject": "Вопрос о замене ингредиентов",
            "text": "Подскажите, можно ли заменить обычное молоко растительным в омлете? Есть ли рекомендации по пропорциям?",
        },
        {
            "name": "Анна Кузнецова",
            "email": "anna.demo@example.com",
            "subject": "Предложение для поиска рецептов",
            "text": "Фильтр по времени помогает выбирать быстрые блюда. Хотелось бы также искать рецепты по названию или ингредиенту.",
        },
    ]

    created_count = 0
    for data in feedback_data:
        # Email и тема позволяют найти тот же пример при повторном запуске.
        feedback, created = Feedback.objects.get_or_create(
            email=data["email"],
            subject=data["subject"],
            defaults={"name": data["name"], "text": data["text"]},
        )
        feedback.full_clean()
        created_count += int(created)
    return created_count


def main():
    # Скрипт запускается отдельно от manage.py, поэтому подключаем Django сами.
    # Python добавляет папку скрипта в путь поиска модулей, где находится config.
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()

    # Модели импортируем после setup(), когда Django загрузил приложения.
    from django.contrib.auth import get_user_model
    from django.db import transaction

    from recipes.models import Category, Comment, Favorite, Recipe

    User = get_user_model()
    password = "CulinaryDemo2026!"

    # Если любой шаг завершится ошибкой, изменения всей операции откатятся.
    with transaction.atomic():
        # get_or_create возвращает пару: объект и признак его создания.
        # defaults применяется только при создании новой записи.
        chef, chef_created = User.objects.get_or_create(
            username="demo_chef",
            defaults={
                "first_name": "Анна",
                "email": "chef@example.com",
                "role": User.Role.CHEF,
                "is_confirmed": True,
            },
        )
        pending_chef, pending_chef_created = User.objects.get_or_create(
            username="demo_pending_chef",
            defaults={
                "first_name": "Ольга",
                "email": "pending-chef@example.com",
                "role": User.Role.CHEF,
                "is_confirmed": False,
            },
        )
        reader, reader_created = User.objects.get_or_create(
            username="фф",
            defaults={
                "first_name": "Иван",
                "email": "reader@example.com",
                "role": User.Role.ENTHUSIAST,
            },
        )

        demo_users = (
            (chef, chef_created, User.Role.CHEF),
            (pending_chef, pending_chef_created, User.Role.CHEF),
            (reader, reader_created, User.Role.ENTHUSIAST),
        )
        for user, created, expected_role in demo_users:
            if user.role != expected_role or user.is_staff or user.is_superuser:
                raise ValueError(
                    f"Имя {user.username} занято аккаунтом с другим назначением."
                )
            if created:
                # set_password сохраняет хеш пароля вместо открытого текста.
                user.set_password(password)
                user.full_clean()
                user.save()

        # Подтверждаем и demo_chef, созданного до появления статуса.
        if not chef.is_confirmed:
            chef.is_confirmed = True
            chef.save(update_fields=["is_confirmed"])

        # Словари содержат значения будущих полей Recipe.
        recipes_data = [
            {
                "title": "Омлет с помидорами",
                "category": "Завтраки",
                "description": "Простой завтрак на сковороде.",
                "ingredients": "Яйца — 2 шт.\nПомидор — 1 шт.\nМолоко — 30 мл\nМасло — 1 ч. л.",
                "steps": "Нарежьте помидор.\nВзбейте яйца с молоком.\nОбжарьте помидор на масле.\nДобавьте яйца и готовьте под крышкой до готовности.",
                "cooking_time": 15,
            },
            {
                "title": "Овощной суп",
                "category": "Обеды",
                "description": "Лёгкий суп из доступных овощей.",
                "ingredients": "Картофель — 2 шт.\nМорковь — 1 шт.\nЛук — 1 шт.\nВода — 1 л\nСоль — по вкусу",
                "steps": "Очистите и нарежьте овощи.\nДоведите воду до кипения.\nДобавьте овощи и варите до мягкости.\nПосолите по вкусу.",
                "cooking_time": 35,
            },
            {
                "title": "Паста с томатным соусом",
                "category": "Ужины",
                "description": "Паста с чесноком и томатами.",
                "ingredients": "Макароны — 200 г\nТоматы — 300 г\nЧеснок — 2 зубчика\nМасло — 1 ст. л.",
                "steps": "Отварите макароны по инструкции на упаковке.\nИзмельчите чеснок и томаты.\nПрогрейте чеснок на масле, добавьте томаты и тушите 10 минут.\nСмешайте соус с макаронами.",
                "cooking_time": 25,
            },
            {
                "title": "Запечённые яблоки",
                "category": "Десерты",
                "description": "Тёплый яблочный десерт с корицей.",
                "ingredients": "Яблоки — 2 шт.\nСахар — 2 ч. л.\nКорица — по вкусу",
                "steps": "Удалите сердцевины яблок.\nПоложите внутрь сахар и корицу.\nЗапекайте при 180 °C около 25 минут до мягкости.",
                "cooking_time": 30,
            },
        ]

        created_recipes = 0
        for data in recipes_data:
            category, _ = Category.objects.get_or_create(name=data["category"])
            category.full_clean()

            # author + title служат ключом поиска для нашего наполнения.
            recipe, created = Recipe.objects.get_or_create(
                author=chef,
                title=data["title"],
                defaults={
                    "category": category,
                    "description": data["description"],
                    "ingredients": data["ingredients"],
                    "steps": data["steps"],
                    "cooking_time": data["cooking_time"],
                },
            )
            # full_clean запускает проверки полей, включая MinValueValidator.
            recipe.full_clean()
            created_recipes += int(created)

            comment, _ = Comment.objects.get_or_create(
                recipe=recipe,
                author=reader,
                text="Спасибо за рецепт! Инструкция понятная, попробую приготовить.",
            )
            comment.full_clean()

            favorite, _ = Favorite.objects.get_or_create(user=reader, recipe=recipe)
            favorite.full_clean()

        created_feedback = seed_feedback()

    print(f"Наполнение завершено. Новых рецептов: {created_recipes}.")
    print(f"Новых обращений: {created_feedback}.")
    print(f"Подтверждённый шеф: {chef.username}.")
    pending_status = "подтверждён" if pending_chef.is_confirmed else "ждёт подтверждения"
    print(f"Шеф для демонстрации подтверждения: {pending_chef.username} ({pending_status}).")
    print(f"Любитель кулинарии: {reader.username}.")
    print("Пароль новых аккаунтов: CulinaryDemo2026!")
    print("Для входа в админку используйте своего суперпользователя.")


if __name__ == "__main__":
    main()
