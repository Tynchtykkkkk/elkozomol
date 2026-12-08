from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Count, F
from django.urls import reverse

from core.constants import CATEGORIES, STATUSES

CATEGORY_CHOICES = [(c, c) for c in CATEGORIES]
STATUS_CHOICES = [(s, s) for s in STATUSES]
URGENCY_CHOICES = [(1, "1"), (2, "2"), (3, "3")]


def validate_image_size(f):
    if f.size > 5 * 1024 * 1024:
        raise ValidationError("Максимальный размер файла — 5 МБ.")


IMAGE_VALIDATORS = [FileExtensionValidator(["jpg", "jpeg", "png", "webp"]), validate_image_size]


class ReportQuerySet(models.QuerySet):
    def ranked(self):
        # приоритет = число голосов + срочность * 5
        return self.annotate(vote_total=Count("votes", distinct=True)).annotate(
            priority=F("vote_total") + F("urgency") * 5)


class Report(models.Model):
    number = models.CharField(max_length=16, unique=True, blank=True, editable=False)
    title = models.CharField(max_length=120)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    city = models.CharField(max_length=80)
    district = models.CharField(max_length=80, blank=True)
    address = models.CharField(max_length=200, blank=True)
    lat = models.FloatField()
    lng = models.FloatField()
    photo = models.ImageField(upload_to="reports/%Y/%m/", blank=True, validators=IMAGE_VALIDATORS)
    after_photo = models.ImageField(upload_to="reports/after/%Y/%m/", blank=True, validators=IMAGE_VALIDATORS)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                               related_name="reports")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="new")
    urgency = models.PositiveSmallIntegerField(choices=URGENCY_CHOICES, default=1)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    objects = ReportQuerySet.as_manager()

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.number} {self.title}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.number:
            self.number = f"EK-{self.pk:06d}"
            super().save(update_fields=["number"])

    def get_absolute_url(self):
        return reverse("reports:detail", args=[self.pk])


class StatusHistory(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="history")
    old_status = models.CharField(max_length=12, blank=True)
    new_status = models.CharField(max_length=12)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    comment = models.CharField(max_length=300, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created", "id"]


class Vote(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["report", "user"], name="one_vote_per_user")]
