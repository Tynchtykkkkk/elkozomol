from django.contrib import admin

from .models import Report, StatusHistory, Vote


class HistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("number", "title", "category", "city", "status", "urgency", "created")
    list_filter = ("status", "category", "city")
    search_fields = ("number", "title", "description", "city")
    inlines = [HistoryInline]


admin.site.register(Vote)
