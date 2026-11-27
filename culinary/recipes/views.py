from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from accounts.models import User
from .forms import CategoryForm, CommentForm, FeedbackForm, RecipeFilterForm, RecipeForm
from .models import Category, Comment, Recipe, Favorite
from .notifications import notify_recipe_created, notify_new_comment
# Create your views here.


def feedback(request):
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Спасибо! Ваше сообщение сохранено.")
            return redirect("feedback")
    else:
        form = FeedbackForm()

    return render(request, "recipes/feedback.html", {"form": form})


@login_required
def recipe_reviews(request):
    if not request.user.is_confirmed_chef:
        return HttpResponseForbidden(
            "Отзывы к своим рецептам доступны подтверждённым шеф-поварам."
        )

    comments = (
        Comment.objects.filter(
            recipe__author=request.user,
        )
        .select_related("recipe", "author")
        .order_by("-created_at", "-pk")
    )

    return render(
        request,
        "recipes/recipe_reviews.html",
        {"comments": comments},
    )


@login_required
def my_comments(request):
    if request.user.role != User.Role.ENTHUSIAST:
        return HttpResponseForbidden("Эта страница доступна любителям кулинарии.")

    comments = request.user.comments.select_related("recipe").order_by(
        "-created_at",
        "-pk",
    )
    return render(
        request,
        "recipes/my_comments.html",
        {"comments": comments},
    )


@login_required
def category_list(request):
    if not request.user.is_confirmed_chef:
        return HttpResponseForbidden(
            "Управление категориями доступно подтверждённым шеф-поварам."
        )

    categories = Category.objects.order_by("name")
    return render(request, "recipes/category_list.html", {"categories": categories})


@login_required
def category_create(request):
    if not request.user.is_confirmed_chef:
        return HttpResponseForbidden(
            "Управление категориями доступно подтверждённым шеф-поварам."
        )

    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("category_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "recipes/category_form.html",
        {"form": form, "page_title": "Добавить категорию"},
    )


@login_required
def category_edit(request, pk):
    if not request.user.is_confirmed_chef:
        return HttpResponseForbidden(
            "Управление категориями доступно подтверждённым шеф-поварам."
        )

    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)

    return render(
        request,
        "recipes/category_form.html",
        {"form": form, "page_title": "Редактировать категорию"},
    )


def recipe_list(request):
    filter_form = RecipeFilterForm(request.GET)
    recipes = Recipe.objects.select_related(
        "author",
        "category",
    ).order_by("title")

    if filter_form.is_valid():
        category = filter_form.cleaned_data["category"]
        max_time = filter_form.cleaned_data["max_time"]
        sort = filter_form.cleaned_data["sort"]

        if category:
            recipes = recipes.filter(category=category)
        if max_time is not None:
            recipes = recipes.filter(cooking_time__lte=max_time)

        if sort == "time":
            recipes = recipes.order_by("cooking_time", "title", "pk")
        elif sort == "popular":
            recipes = recipes.annotate(
                favorite_count=Count("favorites"),
            ).order_by("-favorite_count", "title", "pk")

    return render(
        request,
        "recipes/recipe_list.html",
        {"recipes": recipes, "filter_form": filter_form},
    )


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    can_comment = (
        request.user.is_authenticated and request.user.role == User.Role.ENTHUSIAST
    )

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        if not can_comment:
            return HttpResponseForbidden("Комментарии доступны любителям кулинарии.")

        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.recipe = recipe
            comment.save()

            notify_new_comment(comment)

            return redirect("recipe_detail", pk=recipe.pk)
    else:
        form = CommentForm()

    comments = recipe.comments.select_related("author").order_by("-created_at")

    is_favorite = False

    if can_comment:
        is_favorite = Favorite.objects.filter(
            user=request.user,
            recipe=recipe,
        ).exists()

    return render(
        request,
        "recipes/recipe_detail.html",
        {
            "recipe": recipe,
            "comments": comments,
            "form": form,
            "can_comment": can_comment,
            "is_favorite": is_favorite,
        },
    )


@login_required
@require_POST
def toggle_favorite(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)

    if request.user.role != User.Role.ENTHUSIAST:
        return HttpResponseForbidden("Избранное доступно любителям кулинарии.")

    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        recipe=recipe,
    )

    if not created:
        favorite.delete()

    return redirect("recipe_detail", pk=recipe.pk)


@login_required
def favorite_list(request):
    if request.user.role != User.Role.ENTHUSIAST:
        return HttpResponseForbidden("Избранное доступно любителям кулинарии.")
    recipes = (
        Recipe.objects.filter(
            favorites__user=request.user,
        )
        .select_related("author", "category")
        .order_by("title")
    )

    return render(
        request,
        "recipes/recipe_list.html",
        {"recipes": recipes, "page_title": "Мои избранные рецепты"},
    )


@login_required
def my_recipes(request):
    if not request.user.is_confirmed_chef:
        return HttpResponseForbidden("Эта страница доступна подтверждённым шеф-поварам.")

    recipes = (
        Recipe.objects.filter(
            author=request.user,
        )
        .select_related("author", "category")
        .order_by("title")
    )

    return render(
        request,
        "recipes/recipe_list.html",
        {
            "recipes": recipes,
            "page_title": "Мои рецепты",
        },
    )


@login_required
def recipe_create(request):
    if not request.user.is_confirmed_chef:
        return HttpResponseForbidden(
            "Добавлять рецепты могут только подтверждённые шеф-повара."
        )

    if request.method == "POST":
        form = RecipeForm(request.POST)

        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()

            notify_recipe_created(recipe)

            return redirect("recipe_detail", pk=recipe.pk)
    else:
        form = RecipeForm()

    return render(request, "recipes/recipe_form.html", {"form": form})


@login_required
def recipe_edit(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)

    if not request.user.is_confirmed_chef or recipe.author_id != request.user.pk:
        return HttpResponseForbidden(
            "Редактировать рецепт может только его автор со статусом "
            "подтверждённого шеф-повара."
        )

    if request.method == "POST":
        form = RecipeForm(request.POST, instance=recipe)

        if form.is_valid():
            form.save()
            return redirect("recipe_detail", pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)

    return render(
        request,
        "recipes/recipe_form.html",
        {
            "form": form,
            "page_title": "Редактировать рецепт",
        },
    )
