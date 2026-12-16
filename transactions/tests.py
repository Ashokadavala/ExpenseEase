from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from .models import Category, Transaction


class TransactionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="StrongPass!123")
        self.other = User.objects.create_user(username="other", password="StrongPass!123")
        self.income = Category.objects.get(name="Salary", category_type="income")
        self.expense = Category.objects.get(name="Food", category_type="expense")
        self.client.force_login(self.user)

    def create_transaction(self, category=None, kind="expense", amount="100.00"):
        return Transaction.objects.create(
            user=self.user,
            title="Test transaction",
            amount=Decimal(amount),
            transaction_type=kind,
            category=category or self.expense,
            date="2026-12-16",
            payment_method="cash",
        )

    def test_user_cannot_view_another_users_transaction(self):
        foreign = Transaction.objects.create(
            user=self.other, title="Private", amount=Decimal("50"),
            transaction_type="expense", category=self.expense, date="2026-12-16",
        )
        response = self.client.get(reverse("transactions:update", args=[foreign.pk]))
        self.assertEqual(response.status_code, 404)

    def test_transaction_creation_and_calculations(self):
        self.create_transaction(self.income, "income", "500.00")
        self.create_transaction(self.expense, "expense", "125.25")
        income = sum(
            (item.amount for item in Transaction.objects.filter(
                user=self.user, transaction_type="income")),
            Decimal("0"),
        )
        expenses = sum(
            (item.amount for item in Transaction.objects.filter(
                user=self.user, transaction_type="expense")),
            Decimal("0"),
        )
        self.assertEqual(income, Decimal("500.00"))
        self.assertEqual(expenses, Decimal("125.25"))
        self.assertEqual(income - expenses, Decimal("374.75"))

    def test_invalid_category_type_is_rejected(self):
        with self.assertRaises(Exception):
            Transaction.objects.create(
                user=self.user, title="Invalid", amount=Decimal("10"),
                transaction_type="income", category=self.expense, date="2026-12-16",
            )

    def test_csv_export_contains_user_records_only(self):
        self.create_transaction()
        Transaction.objects.create(
            user=self.other, title="Other record", amount=Decimal("999"),
            transaction_type="expense", category=self.expense, date="2026-12-16",
        )
        response = self.client.get(reverse("transactions:export"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Test transaction", content)
        self.assertNotIn("Other record", content)


class TransactionAPITests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="apiuser", password="StrongPass!123")
        self.category = Category.objects.get(name="Food", category_type="expense")
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    def test_api_list_is_user_isolated(self):
        other = User.objects.create_user(username="apiother", password="StrongPass!123")
        Transaction.objects.create(
            user=other, title="Private", amount=Decimal("10"),
            transaction_type="expense", category=self.category, date="2026-12-16",
        )
        response = self.api.get("/api/transactions/transactions/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    def test_api_requires_authentication(self):
        response = APIClient().get("/api/transactions/transactions/")
        self.assertIn(response.status_code, (401, 403))

# Create your tests here.
