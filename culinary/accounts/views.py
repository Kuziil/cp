from django.http import request
from django.shortcuts import redirect, render
from .forms import RegestrationForm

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