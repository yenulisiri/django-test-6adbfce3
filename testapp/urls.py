from django.urls import path
from . import views

urlpatterns = [
    path('accounts/', views.AccountListAPIView.as_view(), name='account-list'),
    path('accounts/<int:pk>/', views.AccountDetailAPIView.as_view(), name='account-detail'),
    path('accounts/<int:pk>/deposit/', views.DepositAPIView.as_view(), name='deposit'),
    path('accounts/<int:pk>/withdraw/', views.WithdrawAPIView.as_view(), name='withdraw'),
    path('accounts/<int:pk>/transfer/', views.TransferAPIView.as_view(), name='transfer'),
    path('accounts/<int:pk>/transactions/', views.TransactionListAPIView.as_view(), name='transaction-list'),
]