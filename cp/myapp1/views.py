from django.db.models import Count
from django.shortcuts import render

from .models import Discipline, Student


def home(request):
    students1 = Student.objects.filter(
        birth_date__range=("2026-01-01", "2026-06-01")
    ).order_by("-birth_date")

    students2 = (
        Student.objects.filter(
            studentdiscipline__discipline__name="Языки программирования",
            studentdiscipline__mark__value="2",
        )
        .order_by("last_name", "first_name", "patronymic")
        .distinct()
    )

    disciplines = Discipline.objects.annotate(student_count=Count("student"))

    students4 = (
        Student.objects.filter(studentdiscipline__mark__value="2")
        .exclude(studentdiscipline__mark__value="5")
        .distinct()
    )

    students5 = Student.objects.annotate(discipline_count=Count("disciplines")).filter(
        discipline_count__gt=3
    )

    return render(
        request,
        "myapp1/home.html",
        {
            "students1": students1,
            "students2": students2,
            "disciplines": disciplines,
            "students4": students4,
            "students5": students5,
        },
    )
