from django.urls import path

from . import views

app_name = "dashboard"
urlpatterns = [
    path("", views.index, name="index"),
    path("api/stats/", views.stats_api, name="stats"),
    path("reports/", views.report_manage, name="reports"),
    path("reports/<int:pk>/edit/", views.report_edit, name="edit"),
    path("reports/<int:pk>/status/", views.report_status, name="status"),
    path("reports/<int:pk>/delete/", views.report_delete, name="delete"),
    path("users/", views.users_list, name="users"),
    path("users/<int:pk>/role/", views.user_role, name="role"),
]
