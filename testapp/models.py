from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
from django.core.validators import MinValueValidator

class Account(models.Model):
    account_id = models.AutoField(primary_key=True)
    owner_name = models.CharField(max_length=255)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00, validators=[MinValueValidator(Decimal('0.00'))])
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='accounts')

    def __str__(self):
        return f"Account ID: {self.account_id}, Owner: {self.owner_name}"

class Transaction(models.Model):
    transaction_id = models.AutoField(primary_key=True)
    date = models.DateTimeField(auto_now_add=True)
    TRANSACTION_TYPES = (
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('transfer', 'Transfer'),
    )
    type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=15, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    description = models.CharField(max_length=255, blank=True, null=True)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    related_account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name='related_transactions')


    def __str__(self):
        return f"Transaction ID: {self.transaction_id}, Type: {self.type}, Amount: {self.amount}"