from django.urls import path
from . import views

urlpatterns = [
    path("", views.recipe_list, name="recipe_list"),
    path("feedback/", views.feedback, name="feedback"),
    path("my-recipes/", views.my_recipes, name="my_recipes"),
    path("recipe-reviews/", views.recipe_reviews, name="recipe_reviews"),
    path("my-comments/", views.my_comments, name="my_comments"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/create/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_edit, name="category_edit"),
    path("recipes/<int:pk>/", views.recipe_detail, name="recipe_detail"),
    path("recipes/<int:pk>/favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("favorite/", views.favorite_list, name="favorite_list"),
    path("recipes/create/", views.recipe_create, name="recipe_create"),
    path("recipes/<int:pk>/edit/", views.recipe_edit, name="recipe_edit"),
]

