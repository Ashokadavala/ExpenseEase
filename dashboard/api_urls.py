from django.urls import path
from .views import dashboard_api, monthly_reports_api

urlpatterns = [
    path("summary/", dashboard_api, name="api-dashboard"),
    path("monthly-report/", monthly_reports_api, name="api-monthly-report"),
]
