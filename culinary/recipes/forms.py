from django import forms
from .models import Category, Comment, Recipe


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        labels = {"name": "Название категории"}

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]

class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = [
            "title",
            "description",
            "ingredients",
            "steps",
            "cooking_time",
            "category",
        ]
