from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CHEF = "chef", "Шеф-повар"
        ENTHUSIAST = "enthusiast", "Любитель кулинарии"

    role = models.CharField(
        verbose_name="Роль",
        max_length=10,
        choices=Role.choices,
        default=Role.ENTHUSIAST,
    )
