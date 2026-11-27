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
            is_confirmed=True,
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

    def test_chef_access_changes_after_confirmation(self):
        chef = User.objects.create_user(username="pending_chef", role=User.Role.CHEF)
        self.client.force_login(chef)

        for view in ("recipe_create", "recipe_reviews"):
            with self.subTest(view=view):
                self.assertEqual(self.client.get(reverse(view)).status_code, 403)

        chef.is_confirmed = True
        chef.save(update_fields=["is_confirmed"])

        for view in ("recipe_create", "recipe_reviews"):
            with self.subTest(view=view):
                self.assertEqual(self.client.get(reverse(view)).status_code, 200)

    def test_edit_requires_confirmed_chef_and_recipe_ownership(self):
        other_chef = User.objects.create_user(
            username="other_chef",
            role=User.Role.CHEF,
            is_confirmed=True,
        )
        recipe = Recipe.objects.create(
            title="Омлет",
            description="Быстрый завтрак",
            ingredients="Два яйца",
            steps="Взбить и приготовить",
            cooking_time=10,
            category=self.category,
            author=self.chef,
        )
        edit_url = reverse("recipe_edit", args=[recipe.pk])

        self.client.force_login(other_chef)
        self.assertEqual(self.client.get(edit_url).status_code, 403)

        self.client.force_login(self.chef)
        self.assertEqual(self.client.get(edit_url).status_code, 200)

        self.chef.is_confirmed = False
        self.chef.save(update_fields=["is_confirmed"])
        self.assertEqual(self.client.get(edit_url).status_code, 403)
