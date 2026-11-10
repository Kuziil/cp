from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import ProfileForm, RegestrationForm


@login_required
def profile_edit(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль сохранён.")
            return redirect("profile_edit")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile_form.html", {"form": form})

def register(request):
    if request.method == "POST":
        form = RegestrationForm(request.POST)
        
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegestrationForm()

    return render(
        request,
        "registration/register.html",
        {
            "form": form,
        }
    )
