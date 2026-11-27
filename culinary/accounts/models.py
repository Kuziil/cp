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

    is_confirmed = models.BooleanField(
        verbose_name="Регистрация подтверждена",
        default=False,
    )

    @property
    def is_confirmed_chef(self):
        return self.role == self.Role.CHEF and self.is_confirmed
