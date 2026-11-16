from django.test import TestCase, override_settings
from django.core import mail
from django.urls import reverse

from accounts.models import User
from .models import Category, Recipe

# Create your tests here.


@override_settings(
    MAILERS={
        "default": {
            "BACKEND": "django.core.mail.backends.locmem.EmailBackend",
        }
    }
)
class RecipeTests(TestCase):
    def setUp(self):
        self.chef = User.objects.create_user(
            username="test_chef",
            email="chef@example.com",
            role=User.Role.CHEF,
        )
        self.category = Category.objects.create(name="Завтраки")

    def test_chef_can_create_recipe(self):
        self.client.force_login(self.chef)

        response = self.client.post(
            reverse("recipe_create"),
            {
                "title": "Омлет",
                "description": "Быстрый завтрак",
                "ingredients": "Два яйца",
                "steps": "Взбить и приготовить",
                "cooking_time": 10,
                "category": self.category.pk,
            },
        )

        self.assertEqual(Recipe.objects.count(), 1)

        recipe = Recipe.objects.get()
        self.assertEqual(recipe.author, self.chef)
        self.assertRedirects(response, reverse("recipe_detail", args=[recipe.pk]))
