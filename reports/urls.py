from django.urls import path
from reports import views

urlpatterns = [
    path("health/", views.health),
    path("reports/monthly/", views.monthly_reports),
    path("audit/logs/", views.audit_logs),
]