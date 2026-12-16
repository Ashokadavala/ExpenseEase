from django.urls import path
from . import views

app_name = "transactions"

urlpatterns = [
    path("", views.transaction_list, name="list"),
    path("add/", views.transaction_create, name="create"),
    path("<int:pk>/edit/", views.transaction_update, name="update"),
    path("<int:pk>/delete/", views.transaction_delete, name="delete"),
    path("categories/", views.category_list, name="categories"),
    path("reports/", views.reports, name="reports"),
    path("reports/export/", views.export_csv, name="export"),
]
