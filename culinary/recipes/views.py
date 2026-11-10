from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from accounts.models import User
from .forms import CategoryForm, CommentForm, RecipeForm
from .models import Category, Recipe, Favorite
# Create your views here.

@login_required
def category_list(request):
    if request.user.role != User.Role.CHEF:
        return HttpResponseForbidden("Управление категориями доступно шеф-поварам.")

    categories = Category.objects.order_by("name")
    return render(request, "recipes/category_list.html", {"categories": categories})


@login_required
def category_create(request):
    if request.user.role != User.Role.CHEF:
        return HttpResponseForbidden("Управление категориями доступно шеф-поварам.")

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
    if request.user.role != User.Role.CHEF:
        return HttpResponseForbidden("Управление категориями доступно шеф-поварам.")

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
    recipes = Recipe.objects.select_related(
        "author",
        "category",
    ).order_by("title")

    return render(
        request,
        "recipes/recipe_list.html",
        {"recipes": recipes},
    )

def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    can_comment = (
        request.user.is_authenticated
        and request.user.role == User.Role.ENTHUSIAST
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
        return HttpResponseForbidden(
            "Избранное доступно любителям кулинарии."
        )
    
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
        return HttpResponseForbidden(
            "Избранное доступно любителям кулинарии."
        )
    recipes = Recipe.objects.filter(
        favorites__user=request.user,
    ).select_related("author", "category").order_by("title")

    return render(
        request,
        "recipes/recipe_list.html",
        {
            "recipes": recipes,
            "page_title": "Мои избранные рецепты"
        },
    )

@login_required
def my_recipes(request):
    if request.user.role != User.Role.CHEF:
        return HttpResponseForbidden(
            "Эта страница доступна шеф-поварам."
        )

    recipes = Recipe.objects.filter(
        author=request.user,
    ).select_related("author", "category").order_by("title")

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
    if request.user.role != User.Role.CHEF:
        return HttpResponseForbidden(
            "Добавлять рецепт могут только шеф-повара."
        )

    if request.method == "POST":
        form = RecipeForm(request.POST)

        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()

            return redirect("recipe_detail", pk=recipe.pk)
    else:
        form = RecipeForm()

    return render(
        request,
        "recipes/recipe_form.html",
        {"form": form}
    )

@login_required
def recipe_edit(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)

    if (
        request.user.role != User.Role.CHEF
        or recipe.author_id != request.user.pk
    ):
        return HttpResponseForbidden(
            "Редактировать рецепт может только его автор с ролью шеф-повара."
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
