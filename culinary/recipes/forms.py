from django import forms
from .models import Category, Comment, Feedback, Recipe


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["name", "email", "subject", "text"]
        labels = {
            "name": "Ваше имя",
            "email": "Электронная почта для ответа",
            "subject": "Тема",
            "text": "Сообщение",
        }


class RecipeFilterForm(forms.Form):
    category = forms.ModelChoiceField(
        queryset=Category.objects.order_by("name"),
        required=False,
        label="Категория",
        empty_label="Все категории",
    )
    max_time = forms.IntegerField(
        min_value=1,
        required=False,
        label="Время приготовления до, мин.",
    )
    sort = forms.ChoiceField(
        choices=[
            ("title", "По названию"),
            ("time", "Сначала быстрые"),
            ("popular", "Сначала популярные"),
        ],
        required=False,
        label="Сортировка",
    )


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
