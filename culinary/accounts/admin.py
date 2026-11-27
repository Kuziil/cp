from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# Register your models here.


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Роль пользователя", {"fields": ("role", "is_confirmed")}),
    )

    list_display = UserAdmin.list_display + ("role", "is_confirmed")
    list_filter = UserAdmin.list_filter + ("role", "is_confirmed")

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Роль пользователя", {"fields": ("role",)}),
    )
