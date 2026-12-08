from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from core.i18n import build, get_lang
from reports.models import Report, Vote

from .forms import LoginForm, ProfileForm, RegisterForm


class SiteLoginView(LoginView):
    template_name = "accounts/login.html"
    form_class = LoginForm
    redirect_authenticated_user = True


def register(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    lang = get_lang(request)
    form = RegisterForm(request.POST or None, lang=lang)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, build(lang)["msg_welcome"])
        return redirect("accounts:profile")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    user = request.user
    tab = request.GET.get("tab", "profile")
    mine = Report.objects.filter(author=user).ranked().order_by("-created")
    supported_ids = Vote.objects.filter(user=user).values("report_id")
    supported = Report.objects.filter(pk__in=supported_ids).ranked().order_by("-created")
    stats = {
        "total": Report.objects.filter(author=user).count(),
        "solved": Report.objects.filter(author=user, status="solved").count(),
        "votes_got": Vote.objects.filter(report__author=user).count(),
        "supported": Vote.objects.filter(user=user).count(),
    }
    return render(request, "accounts/profile.html", {"tab": tab, "mine": mine, "supported": supported, "stats": stats})


@login_required
def profile_edit(request):
    lang = get_lang(request)
    form = ProfileForm(request.POST or None, instance=request.user, lang=lang)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, build(lang)["msg_saved"])
        return redirect("accounts:profile")
    return render(request, "accounts/profile_edit.html", {"form": form})
