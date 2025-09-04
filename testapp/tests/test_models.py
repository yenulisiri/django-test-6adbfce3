from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Account, Transaction
from decimal import Decimal

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_account_creation(self):
        account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=100.00)
        self.assertEqual(account.owner_name, 'Test Account')
        self.assertEqual(account.balance, Decimal('100.00'))
        self.assertEqual(account.owner, self.user)

    def test_account_balance_validation(self):
        with self.assertRaises(ValidationError) as context:
            account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=-100.00)
            account.full_clean()  # Trigger validation
        self.assertTrue("Ensure this value is greater than or equal to 0.00." in context.exception.messages)

    def test_account_str_representation(self):
        account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=100.00)
        expected_string = f"Account ID: {account.account_id}, Owner: Test Account"
        self.assertEqual(str(account), expected_string)

    def test_transaction_creation(self):
        account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=100.00)
        transaction = Transaction.objects.create(account=account, type='deposit', amount=50.00)
        self.assertEqual(transaction.type, 'deposit')
        self.assertEqual(transaction.amount, Decimal('50.00'))
        self.assertEqual(transaction.account, account)

    def test_transaction_amount_validation(self):
        account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=100.00)
        with self.assertRaises(ValidationError) as context:
            transaction = Transaction.objects.create(account=account, type='deposit', amount=0.00)
            transaction.full_clean()
        self.assertTrue("Ensure this value is greater than or equal to 0.01." in context.exception.messages)

    def test_transaction_str_representation(self):
        account = Account.objects.create(owner=self.user, owner_name='Test Account', balance=100.00)
        transaction = Transaction.objects.create(account=account, type='deposit', amount=50.00)
        expected_string = f"Transaction ID: {transaction.transaction_id}, Type: deposit, Amount: 50.00"
        self.assertEqual(str(transaction), expected_string)