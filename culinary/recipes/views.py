from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from accounts.models import User
from .forms import CommentForm
from .models import Recipe, Favorite
# Create your views here.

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