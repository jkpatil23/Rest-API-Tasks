from django.urls import path
from .views import (
    TransactionListCreateView,
    TransactionDetailView,
    filter_transactions,
    get_totals
)

urlpatterns = [
    path('transactions/', TransactionListCreateView.as_view(), name='transaction_list'),
    path('transactions/<int:pk>/', TransactionDetailView.as_view(), name='transaction_detail'),
    path('transactions/filter/', filter_transactions, name='filter_transactions'),
    path('totals/', get_totals, name='get_totals'),
]