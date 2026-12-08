from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from core.i18n import build, get_lang

from .forms import ReportForm
from .models import Report, Vote
from .serializers import ReportSerializer
from .services import find_nearby, record_status


def _variants(q):
    # SQLite сравнивает регистр только для латиницы, поэтому пробуем разные варианты написания
    return {q, q.lower(), q.upper(), q.capitalize(), q.title()}


def filtered(params):
    qs = Report.objects.all()
    q = params.get("q", "").strip()
    if q:
        cond = Q()
        for v in _variants(q):
            cond |= (Q(title__icontains=v) | Q(description__icontains=v) | Q(city__icontains=v) |
                     Q(district__icontains=v) | Q(address__icontains=v) | Q(number__icontains=v))
        qs = qs.filter(cond)
    for field in ("category", "city", "status"):
        value = params.get(field, "").strip()
        if value:
            qs = qs.filter(**{field: value})
    return qs


def report_list(request):
    qs = filtered(request.GET).ranked()
    qs = qs.order_by("-created") if request.GET.get("sort") == "new" else qs.order_by("-priority", "-created")
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    cities = Report.objects.order_by("city").values_list("city", flat=True).distinct()
    return render(request, "reports/list.html", {"page": page, "cities": cities, "qs": params.urlencode()})


def report_detail(request, pk):
    report = get_object_or_404(Report.objects.ranked(), pk=pk)
    voted = request.user.is_authenticated and Vote.objects.filter(report=report, user=request.user).exists()
    return render(request, "reports/detail.html", {"r": report, "voted": voted,
                                                   "history": report.history.select_related("changed_by")})


@login_required
def report_create(request):
    lang = get_lang(request)
    form = ReportForm(request.POST or None, request.FILES or None, lang=lang)
    if request.method == "POST" and form.is_valid():
        report = form.save(commit=False)
        report.author = request.user
        report.save()
        record_status(report, "new", request.user)
        messages.success(request, build(lang)["msg_created"].format(n=report.number))
        return redirect(report)
    return render(request, "reports/form.html", {"form": form})


@login_required
@require_POST
def report_vote(request, pk):
    report = get_object_or_404(Report, pk=pk)
    existing = Vote.objects.filter(report=report, user=request.user)
    if existing.exists():
        existing.delete()
    else:
        try:
            Vote.objects.create(report=report, user=request.user)
        except IntegrityError:
            pass
    nxt = request.POST.get("next", "")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(report)


def map_view(request):
    cities = Report.objects.order_by("city").values_list("city", flat=True).distinct()
    return render(request, "reports/map.html", {"cities": cities})


class ReportListAPI(ListAPIView):
    serializer_class = ReportSerializer

    def get_queryset(self):
        return filtered(self.request.query_params).ranked().order_by("-priority")[:1000]


@api_view(["GET"])
def nearby_api(request):
    try:
        lat = float(request.query_params["lat"])
        lng = float(request.query_params["lng"])
    except (KeyError, ValueError):
        return Response({"results": []})
    found = find_nearby(lat, lng, request.query_params.get("category", ""))
    return Response({"results": ReportSerializer(found, many=True).data})
