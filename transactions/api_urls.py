from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, TransactionViewSet

router = DefaultRouter()
router.register("transactions", TransactionViewSet, basename="api-transactions")
router.register("categories", CategoryViewSet, basename="api-categories")

urlpatterns = [
    path("", include(router.urls)),
]
