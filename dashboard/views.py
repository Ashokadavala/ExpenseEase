from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from transactions.models import Transaction


def totals_for(user, **filters):
    queryset = Transaction.objects.filter(user=user, **filters)
    return queryset.aggregate(
        income=Sum("amount", filter=Q(transaction_type="income")),
        expenses=Sum("amount", filter=Q(transaction_type="expense")),
    )


@login_required
def dashboard(request):
    today = timezone.localdate()
    all_totals = totals_for(request.user)
    month_totals = totals_for(
        request.user,
        date__year=today.year,
        date__month=today.month,
    )
    total_income = all_totals["income"] or 0
    total_expenses = all_totals["expenses"] or 0
    recent = Transaction.objects.filter(user=request.user).select_related("category")[:8]

    monthly = (
        Transaction.objects.filter(user=request.user)
        .annotate(month=TruncMonth("date"))
        .values("month", "transaction_type")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )
    monthly_labels = []
    monthly_income = {}
    monthly_expenses = {}
    for row in monthly:
        label = row["month"].strftime("%b %Y")
        if label not in monthly_labels:
            monthly_labels.append(label)
        if row["transaction_type"] == "income":
            monthly_income[label] = float(row["total"])
        else:
            monthly_expenses[label] = float(row["total"])

    category_expenses = (
        Transaction.objects.filter(user=request.user, transaction_type="expense")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    spending = (
        Transaction.objects.filter(user=request.user, transaction_type="expense")
        .order_by("-date")[:10]
        .values_list("date", "amount")
    )
    context = {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": total_income - total_expenses,
        "month_income": month_totals["income"] or 0,
        "month_expenses": month_totals["expenses"] or 0,
        "recent": recent,
        "monthly_labels": monthly_labels,
        "monthly_income": [monthly_income.get(label, 0) for label in monthly_labels],
        "monthly_expenses": [monthly_expenses.get(label, 0) for label in monthly_labels],
        "category_labels": [row["category__name"] for row in category_expenses],
        "category_values": [float(row["total"]) for row in category_expenses],
        "spending_labels": [str(row[0]) for row in reversed(list(spending))],
        "spending_values": [float(row[1]) for row in reversed(list(spending))],
    }
    return render(request, "dashboard/index.html", context)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_api(request):
    today = timezone.localdate()
    all_totals = totals_for(request.user)
    month_totals = totals_for(
        request.user,
        date__year=today.year,
        date__month=today.month,
    )
    income = all_totals["income"] or 0
    expenses = all_totals["expenses"] or 0
    monthly = list(
        Transaction.objects.filter(user=request.user)
        .annotate(month=TruncMonth("date"))
        .values("month", "transaction_type")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )
    category_expenses = list(
        Transaction.objects.filter(user=request.user, transaction_type="expense")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    return Response({
        "total_income": income,
        "total_expenses": expenses,
        "balance": income - expenses,
        "month_income": month_totals["income"] or 0,
        "month_expenses": month_totals["expenses"] or 0,
        "monthly": [
            {
                "month": row["month"].strftime("%Y-%m"),
                "transaction_type": row["transaction_type"],
                "total": row["total"],
            }
            for row in monthly
        ],
        "category_expenses": category_expenses,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def monthly_reports_api(request):
    year = request.query_params.get("year")
    month = request.query_params.get("month")
    transactions = Transaction.objects.filter(user=request.user)
    if year:
        transactions = transactions.filter(date__year=year)
    if month:
        transactions = transactions.filter(date__month=month)
    totals = transactions.aggregate(
        income=Sum("amount", filter=Q(transaction_type="income")),
        expenses=Sum("amount", filter=Q(transaction_type="expense")),
    )
    categories = list(
        transactions.filter(transaction_type="expense")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    return Response({
        "income": totals["income"] or 0,
        "expenses": totals["expenses"] or 0,
        "balance": (totals["income"] or 0) - (totals["expenses"] or 0),
        "category_expenses": categories,
    })

# Create your views here.
