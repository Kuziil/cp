from django.core.validators import MinValueValidator
from django.db import models

# Create your models here.


class Group(models.Model):
    name = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name


class Student(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, blank=True)
    email = models.EmailField(max_length=100)
    birth_date = models.DateField()
    group = models.ForeignKey(Group, on_delete=models.CASCADE)

    disciplines = models.ManyToManyField(
        "Discipline",
        through="StudentDiscipline",
    )

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Discipline(models.Model):
    name = models.CharField(max_length=200)
    semester = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return self.name


class Mark(models.Model):
    MARK_CHOICES = [
        ("2", "Неудовлетворительно"),
        ("3", "Удовлетворительно"),
        ("4", "Хорошо"),
        ("5", "Отлично"),
        ("passed", "Зачтено"),
        ("failed", "Не зачтено"),
        ("not_attested", "Не аттестовано"),
    ]

    value = models.CharField(
        max_length=12,
        choices=MARK_CHOICES,
    )

    def __str__(self):
        return self.get_value_display()


class StudentDiscipline(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE)
    mark = models.ForeignKey(Mark, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "discipline"],
                name="unique_student_discipline",
            ),
        ]
