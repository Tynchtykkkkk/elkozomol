from django.urls import path

from . import views

app_name = "reports"
urlpatterns = [
    path("reports/", views.report_list, name="list"),
    path("reports/new/", views.report_create, name="create"),
    path("reports/<int:pk>/", views.report_detail, name="detail"),
    path("reports/<int:pk>/vote/", views.report_vote, name="vote"),
    path("map/", views.map_view, name="map"),
    path("api/reports/", views.ReportListAPI.as_view(), name="api_list"),
    path("api/nearby/", views.nearby_api, name="api_nearby"),
]
