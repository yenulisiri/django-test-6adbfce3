from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Account, Transaction
from testapp.serializers import AccountSerializer, TransactionSerializer, UserSerializer
from decimal import Decimal

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=100.00)

    def test_account_serializer_valid_data(self):
        data = {'owner_name': 'Updated Account'}
        serializer = AccountSerializer(self.account, data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.account.refresh_from_db()
        self.assertEqual(self.account.owner_name, 'Updated Account')

    def test_account_serializer_invalid_data(self):
        data = {'balance': -100.00}
        serializer = AccountSerializer(self.account, data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('balance', serializer.errors)

    def test_transaction_serializer_valid_data(self):
        data = {'type': 'withdrawal', 'amount': 20.00, 'account': self.account.account_id}
        serializer = TransactionSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        transaction = serializer.save()
        self.assertEqual(transaction.type, 'withdrawal')
        self.assertEqual(transaction.amount, Decimal('20.00'))

    def test_transaction_serializer_invalid_data(self):
        data = {'amount': 0.00, 'account': self.account.account_id}
        serializer = TransactionSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('amount', serializer.errors)

    def test_user_serializer(self):
        serializer = UserSerializer(self.user)
        self.assertEqual(serializer.data['username'], 'testuser')
        self.assertEqual(serializer.data['email'], 'test@example.com')