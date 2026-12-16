from django.contrib import admin
from .models import Category, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "category_type", "is_default")
    list_filter = ("category_type", "is_default")
    search_fields = ("name",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "amount", "transaction_type", "category", "date")
    list_filter = ("transaction_type", "date", "category")
    search_fields = ("title", "description", "user__username")
    autocomplete_fields = ("category",)

# Register your models here.
