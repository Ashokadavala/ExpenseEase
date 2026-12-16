from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from transactions.models import Category, Transaction


class DashboardTests(TestCase):
    def test_dashboard_uses_database_calculations(self):
        user = User.objects.create_user(username="dashboard", password="StrongPass!123")
        income = Category.objects.get(name="Salary", category_type="income")
        expense = Category.objects.get(name="Food", category_type="expense")
        Transaction.objects.create(
            user=user, title="Salary", amount=Decimal("2000"),
            transaction_type="income", category=income, date="2026-12-16",
        )
        Transaction.objects.create(
            user=user, title="Groceries", amount=Decimal("450"),
            transaction_type="expense", category=expense, date="2026-12-16",
        )
        self.client.force_login(user)
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "2000")
        self.assertContains(response, "450")

# Create your tests here.
