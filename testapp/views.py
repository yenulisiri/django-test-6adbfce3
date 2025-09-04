from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Account, Transaction
from .serializers import AccountSerializer, TransactionSerializer
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from decimal import Decimal

class AccountListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        accounts = Account.objects.filter(owner=request.user)
        serializer = AccountSerializer(accounts, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = AccountSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AccountDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_account(self, pk, user):
        try:
            return Account.objects.get(pk=pk, owner=user)
        except Account.DoesNotExist:
            return None

    def get(self, request, pk):
        account = self.get_account(pk, request.user)
        if account:
            serializer = AccountSerializer(account)
            return Response(serializer.data)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        account = self.get_account(pk, request.user)
        if account:
            serializer = AccountSerializer(account, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk):
        account = self.get_account(pk, request.user)
        if account:
            account.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(status=status.HTTP_404_NOT_FOUND)


class DepositAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        account = get_object_or_404(Account, pk=pk, owner=request.user)
        amount = Decimal(request.data.get('amount', '0'))

        if amount <= 0:
            return Response({'error': 'Amount must be positive.'}, status=status.HTTP_400_BAD_REQUEST)

        account.balance += amount
        account.save()

        Transaction.objects.create(
            account=account,
            type='deposit',
            amount=amount,
            description='Deposit'
        )

        serializer = AccountSerializer(account)
        return Response(serializer.data)


class WithdrawAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        account = get_object_or_404(Account, pk=pk, owner=request.user)
        amount = Decimal(request.data.get('amount', '0'))

        if amount <= 0:
            return Response({'error': 'Amount must be positive.'}, status=status.HTTP_400_BAD_REQUEST)

        if account.balance < amount:
            return Response({'error': 'Insufficient balance.'}, status=status.HTTP_400_BAD_REQUEST)

        account.balance -= amount
        account.save()

        Transaction.objects.create(
            account=account,
            type='withdrawal',
            amount=amount,
            description='Withdrawal'
        )

        serializer = AccountSerializer(account)
        return Response(serializer.data)


class TransferAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        from_account = get_object_or_404(Account, pk=pk, owner=request.user)
        to_account_id = request.data.get('to_account')
        amount = Decimal(request.data.get('amount', '0'))

        try:
          to_account = Account.objects.get(pk=to_account_id)
        except Account.DoesNotExist:
            return Response({'error': 'Receiver account not found.'}, status=status.HTTP_400_BAD_REQUEST)


        if amount <= 0:
            return Response({'error': 'Amount must be positive.'}, status=status.HTTP_400_BAD_REQUEST)

        if from_account.balance < amount:
            return Response({'error': 'Insufficient balance.'}, status=status.HTTP_400_BAD_REQUEST)


        from_account.balance -= amount
        from_account.save()


        to_account.balance += amount
        to_account.save()

        Transaction.objects.create(
            account=from_account,
            type='transfer',
            amount=amount,
            description=f'Transfer to account {to_account.account_id}',
            related_account = to_account
        )

        Transaction.objects.create(
            account=to_account,
            type='transfer',
            amount=amount,
            description=f'Transfer from account {from_account.account_id}',
            related_account=from_account
        )

        serializer = AccountSerializer(from_account)
        return Response(serializer.data)


class TransactionListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        account = get_object_or_404(Account, pk=pk, owner=request.user)
        transactions = Transaction.objects.filter(account=account)
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data)