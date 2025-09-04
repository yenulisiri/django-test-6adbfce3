from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Account, Transaction
from decimal import Decimal

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.account1 = Account.objects.create(owner=self.user, owner_name='Account 1', balance=1000.00)
        self.account2 = Account.objects.create(owner=self.user, owner_name='Account 2', balance=500.00)

    def test_account_list_api_view(self):
        url = reverse('account-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_account_list_api_view_post(self):
        url = reverse('account-list')
        data = {'owner_name': 'New Account'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Account.objects.count(), 3)
        self.assertEqual(Account.objects.last().owner_name, 'New Account')
        self.assertEqual(Account.objects.last().owner, self.user)

    def test_account_detail_api_view_get(self):
        url = reverse('account-detail', kwargs={'pk': self.account1.account_id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['owner_name'], 'Account 1')

    def test_account_detail_api_view_put(self):
        url = reverse('account-detail', kwargs={'pk': self.account1.account_id})
        data = {'owner_name': 'Updated Account Name'}
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.account1.refresh_from_db()
        self.assertEqual(self.account1.owner_name, 'Updated Account Name')

    def test_account_detail_api_view_delete(self):
        url = reverse('account-detail', kwargs={'pk': self.account1.account_id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Account.objects.count(), 1)

    def test_deposit_api_view(self):
        url = reverse('deposit', kwargs={'pk': self.account1.account_id})
        data = {'amount': 500.00}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.account1.refresh_from_db()
        self.assertEqual(self.account1.balance, Decimal('1500.00'))
        self.assertEqual(Transaction.objects.count(), 1)
        self.assertEqual(Transaction.objects.first().type, 'deposit')
        self.assertEqual(Transaction.objects.first().amount, Decimal('500.00'))

    def test_deposit_api_view_negative_amount(self):
        url = reverse('deposit', kwargs={'pk': self.account1.account_id})
        data = {'amount': -100.00}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.account1.refresh_from_db()
        self.assertEqual(self.account1.balance, Decimal('1000.00')) # Balance Unchanged
        self.assertEqual(Transaction.objects.count(), 0) # No transaction created

    def test_withdraw_api_view(self):
        url = reverse('withdraw', kwargs={'pk': self.account1.account_id})
        data = {'amount': 400.00}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.account1.refresh_from_db()
        self.assertEqual(self.account1.balance, Decimal('600.00'))
        self.assertEqual(Transaction.objects.count(), 1)
        self.assertEqual(Transaction.objects.first().type, 'withdrawal')
        self.assertEqual(Transaction.objects.first().amount, Decimal('400.00'))

    def test_withdraw_api_view_insufficient_funds(self):
        url = reverse('withdraw', kwargs={'pk': self.account2.account_id})
        data = {'amount': 600.00}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.account2.refresh_from_db()
        self.assertEqual(self.account2.balance, Decimal('500.00')) # balance unchanged
        self.assertEqual(Transaction.objects.count(), 0) # no transaction created

    def test_transfer_api_view(self):
        url = reverse('transfer', kwargs={'pk': self.account1.account_id})
        data = {'to_account': self.account2.account_id, 'amount': 300.00}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.account1.refresh_from_db()
        self.account2.refresh_from_db()
        self.assertEqual(self.account1.balance, Decimal('700.00'))
        self.assertEqual(self.account2.balance, Decimal('800.00'))
        self.assertEqual(Transaction.objects.count(), 2)
        transactions = Transaction.objects.all()
        self.assertEqual(transactions[0].account, self.account1)
        self.assertEqual(transactions[1].account, self.account2)
        self.assertEqual(transactions[0].type, 'transfer')
        self.assertEqual(transactions[1].type, 'transfer')
        self.assertEqual(transactions[0].amount, Decimal('300.00'))
        self.assertEqual(transactions[1].amount, Decimal('300.00'))

    def test_transfer_api_view_insufficient_funds(self):
        url = reverse('transfer', kwargs={'pk': self.account1.account_id})
        data = {'to_account': self.account2.account_id, 'amount': 1100.00}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.account1.refresh_from_db()
        self.account2.refresh_from_db()
        self.assertEqual(self.account1.balance, Decimal('1000.00')) # Balance Unchanged
        self.assertEqual(self.account2.balance, Decimal('500.00')) # Balance Unchanged
        self.assertEqual(Transaction.objects.count(), 0)

    def test_transaction_list_api_view(self):
        Transaction.objects.create(account=self.account1, type='deposit', amount=100.00)
        Transaction.objects.create(account=self.account1, type='withdrawal', amount=50.00)
        Transaction.objects.create(account=self.account1, type='transfer', amount=25.00)

        url = reverse('transaction-list', kwargs={'pk': self.account1.account_id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

        self.assertEqual(response.data[0]['type'], 'deposit')
        self.assertEqual(Decimal(str(response.data[0]['amount'])), Decimal('100.00')) # Use Decimal for comparison to avoid floating-point issues