from rest_framework import generics
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.db.models import Sum
from .models import Transaction
from .serializers import TransactionSerializer

# ----- CRUD Views -----

class TransactionListCreateView(generics.ListCreateAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer


class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer


# ----- Filter by Date / Category -----

@api_view(['GET'])
def filter_transactions(request):
    category = request.GET.get('category')
    start_date = request.GET.get('start')
    end_date = request.GET.get('end')

    transactions = Transaction.objects.all()

    if category:
        transactions = transactions.filter(category=category)

    if start_date and end_date:
        transactions = transactions.filter(date__range=[start_date, end_date])

    serializer = TransactionSerializer(transactions, many=True)
    return Response(serializer.data)


# ----- Get Totals -----

@api_view(['GET'])
def get_totals(request):
    total_income = Transaction.objects.filter(transaction_type="Income").aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = Transaction.objects.filter(transaction_type="Expense").aggregate(Sum('amount'))['amount__sum'] or 0

    return Response({
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income - total_expense
    })