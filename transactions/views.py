import csv
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from .forms import TransactionForm
from .models import Category, Transaction
from .serializers import CategorySerializer, TransactionSerializer


@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user)
    search = request.GET.get("search", "").strip()
    transaction_type = request.GET.get("type", "")
    category = request.GET.get("category", "")
    start_date = request.GET.get("start_date", "")
    end_date = request.GET.get("end_date", "")
    if search:
        transactions = transactions.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )
    if transaction_type in ("income", "expense"):
        transactions = transactions.filter(transaction_type=transaction_type)
    if category:
        transactions = transactions.filter(category_id=category)
    if start_date:
        transactions = transactions.filter(date__gte=start_date)
    if end_date:
        transactions = transactions.filter(date__lte=end_date)
    context = {
        "transactions": transactions,
        "categories": Category.objects.all(),
    }
    return render(request, "transactions/list.html", context)


@login_required
def transaction_create(request):
    form = TransactionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        transaction = form.save(commit=False)
        transaction.user = request.user
        transaction.save()
        messages.success(request, "Transaction added successfully.")
        return redirect("transactions:list")
    return render(request, "transactions/form.html", {"form": form, "action": "Add"})


@login_required
def transaction_update(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    form = TransactionForm(request.POST or None, instance=transaction)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Transaction updated successfully.")
        return redirect("transactions:list")
    return render(request, "transactions/form.html", {"form": form, "action": "Edit"})


@login_required
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == "POST":
        transaction.delete()
        messages.success(request, "Transaction deleted successfully.")
        return redirect("transactions:list")
    return render(request, "transactions/delete.html", {"transaction": transaction})


@login_required
def category_list(request):
    return render(request, "transactions/categories.html", {
        "categories": Category.objects.all()
    })


@login_required
def reports(request):
    transactions = Transaction.objects.filter(user=request.user)
    period = request.GET.get("period", "month")
    today = timezone.localdate()
    if period == "day":
        transactions = transactions.filter(date=today)
    elif period == "week":
        start = today - timedelta(days=today.weekday())
        transactions = transactions.filter(date__gte=start, date__lte=today)
    elif period == "year":
        transactions = transactions.filter(date__year=today.year)
    else:
        transactions = transactions.filter(date__year=today.year, date__month=today.month)
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    if start_date:
        transactions = transactions.filter(date__gte=start_date)
    if end_date:
        transactions = transactions.filter(date__lte=end_date)
    totals = transactions.aggregate(
        income=Sum("amount", filter=Q(transaction_type="income")),
        expenses=Sum("amount", filter=Q(transaction_type="expense")),
    )
    category_totals = (
        transactions.filter(transaction_type="expense")
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    return render(request, "transactions/reports.html", {
        "transactions": transactions,
        "totals": totals,
        "category_totals": category_totals,
        "period": period,
    })


@login_required
def export_csv(request):
    transactions = Transaction.objects.filter(user=request.user).select_related("category")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    if start_date:
        transactions = transactions.filter(date__gte=start_date)
    if end_date:
        transactions = transactions.filter(date__lte=end_date)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="expenseease-report.csv"'
    writer = csv.writer(response)
    writer.writerow(["Date", "Title", "Type", "Category", "Amount", "Payment Method", "Description"])
    for transaction in transactions:
        writer.writerow([
            transaction.date,
            transaction.title,
            transaction.get_transaction_type_display(),
            transaction.category.name,
            transaction.amount,
            transaction.get_payment_method_display(),
            transaction.description,
        ])
    return response


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ("transaction_type", "category", "date")
    search_fields = ("title", "description")
    ordering_fields = ("date", "amount", "created_at")

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).select_related("category")


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

# Create your views here.
