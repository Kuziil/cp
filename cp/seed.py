import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cp.settings")
django.setup()

from django.db import transaction

from myapp1.models import Discipline, Group, Mark, Student, StudentDiscipline


with transaction.atomic():
    group, _ = Group.objects.get_or_create(name="410")

    disciplines = []
    for name in [
        "Языки программирования",
        "Математика",
        "Базы данных",
        "Физика",
        "История",
    ]:
        discipline, _ = Discipline.objects.get_or_create(name=name, semester=1)
        disciplines.append(discipline)

    marks = {}
    for value in ["2", "3", "4", "5"]:
        marks[value], _ = Mark.objects.get_or_create(value=value)

    students = [
        (
            "Иванов",
            "Иван",
            "Иванович",
            "ivanov@example.com",
            "2026-01-01",
            ["2", "3", "4", "4"],
        ),
        ("Петров", "Пётр", "Петрович", "petrov@example.com", "2026-06-01", ["2", "5"]),
        (
            "Сидорова",
            "Анна",
            "Олеговна",
            "sidorova@example.com",
            "2026-03-15",
            ["4", "2", "3"],
        ),
        (
            "Смирнов",
            "Олег",
            "Андреевич",
            "smirnov@example.com",
            "2025-12-31",
            ["5", "4", "4", "5"],
        ),
        ("Волкова", "Мария", "Игоревна", "volkova@example.com", "2026-06-02", []),
    ]

    for last_name, first_name, patronymic, email, birth_date, grades in students:
        student, _ = Student.objects.update_or_create(
            email=email,
            defaults={
                "last_name": last_name,
                "first_name": first_name,
                "patronymic": patronymic,
                "birth_date": birth_date,
                "group": group,
            },
        )
        for discipline, grade in zip(disciplines, grades):
            StudentDiscipline.objects.update_or_create(
                student=student,
                discipline=discipline,
                defaults={"mark": marks[grade]},
            )

print("Добавлены 5 студентов и 5 дисциплин с тестовыми оценками.")
