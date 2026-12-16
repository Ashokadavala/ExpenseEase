from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    INCOME = "income"
    EXPENSE = "expense"
    CATEGORY_TYPE_CHOICES = (
        (INCOME, "Income"),
        (EXPENSE, "Expense"),
    )

    name = models.CharField(max_length=50)
    category_type = models.CharField(max_length=7, choices=CATEGORY_TYPE_CHOICES)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("category_type", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("name", "category_type"),
                name="unique_category_name_per_type",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"


class Transaction(models.Model):
    INCOME = "income"
    EXPENSE = "expense"
    TYPE_CHOICES = (
        (INCOME, "Income"),
        (EXPENSE, "Expense"),
    )
    PAYMENT_METHOD_CHOICES = (
        ("cash", "Cash"),
        ("card", "Card"),
        ("bank", "Bank Transfer"),
        ("upi", "UPI"),
        ("wallet", "Digital Wallet"),
        ("other", "Other"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    title = models.CharField(max_length=150)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    transaction_type = models.CharField(max_length=7, choices=TYPE_CHOICES)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    date = models.DateField(db_index=True)
    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_METHOD_CHOICES,
        default="cash",
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-date", "-created_at")
        indexes = [
            models.Index(fields=("user", "date"), name="tx_user_date_idx"),
            models.Index(fields=("user", "transaction_type"), name="tx_user_type_idx"),
        ]

    def clean(self):
        super().clean()
        if self.amount is not None and self.amount <= 0:
            raise ValidationError({"amount": "Amount must be greater than zero."})
        if self.category_id and self.category.category_type != self.transaction_type:
            raise ValidationError({
                "category": "The selected category must match the transaction type."
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.amount}"

# Create your models here.
