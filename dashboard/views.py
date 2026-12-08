from django.contrib import messages
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.permissions import admin_required, staff_required
from core.i18n import build, get_lang
from reports.forms import ReportAdminForm, StatusForm
from reports.models import Report
from reports.services import record_status
from reports.views import filtered


def _month(dt):
    return dt.strftime("%Y-%m") if dt else ""


def build_stats():
    by_cat = {r["category"]: r["n"] for r in Report.objects.values("category").annotate(n=Count("id"))}
    created = {_month(r["m"]): r["n"] for r in
               Report.objects.annotate(m=TruncMonth("created")).values("m").annotate(n=Count("id"))}
    solved = {_month(r["m"]): r["n"] for r in
              Report.objects.filter(status="solved").annotate(m=TruncMonth("updated")).values("m").annotate(n=Count("id"))}
    months = sorted(set(created) | set(solved))
    cities = list(Report.objects.values("city").annotate(n=Count("id")).order_by("-n")[:10])
    top = [c["city"] for c in cities]
    geo = {}
    for r in Report.objects.filter(city__in=top).values("city", "category").annotate(n=Count("id")):
        geo.setdefault(r["category"], {})[r["city"]] = r["n"]
    return {
        "by_category": by_cat,
        "months": months,
        "created": [created.get(m, 0) for m in months],
        "solved": [solved.get(m, 0) for m in months],
        "cities": [c["city"] for c in cities],
        "city_counts": [c["n"] for c in cities],
        "geo": {cat: [geo.get(cat, {}).get(city, 0) for city in top] for cat in geo},
    }


@staff_required
def index(request):
    stats = {
        "total": Report.objects.count(),
        "new": Report.objects.filter(status="new").count(),
        "active": Report.objects.exclude(status__in=["solved", "rejected"]).count(),
        "solved": Report.objects.filter(status="solved").count(),
        "users": User.objects.count(),
    }
    return render(request, "dashboard/index.html", {"stats": stats})


@staff_required
def stats_api(request):
    return JsonResponse(build_stats())


@staff_required
def report_manage(request):
    qs = filtered(request.GET).ranked().order_by("-created")
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    cities = Report.objects.order_by("city").values_list("city", flat=True).distinct()
    return render(request, "dashboard/reports.html", {"page": page, "cities": cities, "qs": params.urlencode()})


@staff_required
def report_edit(request, pk):
    report = get_object_or_404(Report, pk=pk)
    lang = get_lang(request)
    form = ReportAdminForm(request.POST or None, request.FILES or None, instance=report, lang=lang)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, build(lang)["msg_saved"])
        return redirect("dashboard:edit", pk=pk)
    return render(request, "dashboard/edit.html", {"form": form, "r": report,
                                                   "status_form": StatusForm(initial={"status": report.status}, lang=lang),
                                                   "history": report.history.select_related("changed_by")})


@staff_required
@require_POST
def report_status(request, pk):
    report = get_object_or_404(Report, pk=pk)
    lang = get_lang(request)
    form = StatusForm(request.POST, request.FILES, lang=lang)
    if form.is_valid():
        old, new = report.status, form.cleaned_data["status"]
        photo = form.cleaned_data.get("after_photo")
        if photo:
            report.after_photo = photo
        report.status = new
        report.save()
        if new != old:
            record_status(report, new, request.user, form.cleaned_data.get("comment", ""), old_status=old)
        messages.success(request, build(lang)["msg_saved"])
    else:
        for errs in form.errors.values():
            messages.error(request, "; ".join(errs))
    nxt = request.POST.get("next", "")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect("dashboard:edit", pk=pk)


@admin_required
@require_POST
def report_delete(request, pk):
    get_object_or_404(Report, pk=pk).delete()
    messages.success(request, build(get_lang(request))["msg_deleted"])
    return redirect("dashboard:reports")


@staff_required
def users_list(request):
    users = User.objects.select_related("profile").annotate(report_count=Count("reports")).order_by("-date_joined")
    return render(request, "dashboard/users.html", {"users": Paginator(users, 20).get_page(request.GET.get("page"))})


@admin_required
@require_POST
def user_role(request, pk):
    user = get_object_or_404(User, pk=pk)
    role = request.POST.get("role")
    if role in ("user", "moderator", "admin") and user != request.user:
        user.profile.role = role
        user.profile.save()
        messages.success(request, build(get_lang(request))["msg_saved"])
    return redirect("dashboard:users")
