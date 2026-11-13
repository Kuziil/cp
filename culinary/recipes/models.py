from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Feedback(models.Model):
    name = models.CharField("Имя", max_length=100)
    email = models.EmailField("Электронная почта")
    subject = models.CharField("Тема", max_length=200)
    text = models.TextField("Сообщение")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Обращение"
        verbose_name_plural = "Обратная связь"

    def __str__(self):
        return self.subject


class Category(models.Model):
    name = models.CharField("Название категории", max_length=100, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name

class Recipe(models.Model):
    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание")
    ingredients = models.TextField("Ингредиенты")
    steps = models.TextField("Шаги приготовления")

    cooking_time = models.PositiveIntegerField(
        verbose_name="Время приготовления, мин.",
        validators=[MinValueValidator(1)]
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        verbose_name="Автор",
        on_delete=models.PROTECT,
        related_name="recipes"
    )

    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        on_delete=models.PROTECT,
        related_name="recipes"
    )

    class Meta:
        verbose_name = "Рецепт"
        verbose_name_plural = "Рецепты"

    def __str__(self):
        return self.title

class Comment(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        verbose_name="Рецепт",
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Автор",
        on_delete=models.CASCADE,
        related_name="comments",
    )
    text = models.TextField("Текст комментария")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"

    def __str__(self):
        return f"Комментарий {self.author} к {self.recipe}"

class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Пользователь",
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    recipe = models.ForeignKey(
        Recipe,
        verbose_name="Рецепт",
        on_delete=models.CASCADE,
        related_name="favorites",
    )

    class Meta:
        verbose_name = "Запись избранного"
        verbose_name_plural = "Избранное"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipe"],
                name="unique_user_recipe_favorite",
            ),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.recipe}"
    

    
