from django.contrib import admin
from .models import Category, Recipe, Comment, Favorite, Feedback
# Register your models here.

admin.site.register(Category)
admin.site.register(Recipe)
admin.site.register(Comment)
admin.site.register(Favorite)
admin.site.register(Feedback)
