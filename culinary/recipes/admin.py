from django.contrib import admin
from .models import Category, Recipe, Comment, Favorite, Feedback
# Register your models here.

admin.site.register(Category)
admin.site.register(Recipe)
admin.site.register(Comment)
admin.site.register(Favorite)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "created_at")
    readonly_fields = ("created_at",)
