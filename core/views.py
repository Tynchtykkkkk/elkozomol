from django.db.models import Count
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.utils.http import url_has_allowed_host_and_scheme

from reports.models import Report

from .constants import CATEGORIES
from .i18n import IDX


def home(request):
    total = Report.objects.count()
    solved = Report.objects.filter(status="solved").count()
    review = Report.objects.filter(status="review").count()
    active = Report.objects.exclude(status__in=["solved", "rejected"]).count()
    counts = dict(Report.objects.values_list("category").annotate(n=Count("id")))
    categories = sorted(({"code": c, "n": counts.get(c, 0)} for c in CATEGORIES), key=lambda x: -x["n"])
    latest = Report.objects.ranked().order_by("-created")[:6]
    return render(request, "core/home.html", {
        "stats": {"total": total, "solved": solved, "review": review, "active": active},
        "categories": categories, "latest": latest,
    })


def about(request):
    return render(request, "core/about.html")


def set_language(request, code):
    if code in IDX:
        request.session["lang"] = code
    nxt = request.GET.get("next", "/")
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = "/"
    return HttpResponseRedirect(nxt)
