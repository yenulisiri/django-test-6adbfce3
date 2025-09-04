from rest_framework import serializers
from .models import Account, Transaction
from django.contrib.auth.models import User

class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['account_id', 'owner_name', 'balance', 'owner']
        read_only_fields = ['account_id', 'balance']

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['transaction_id', 'date', 'type', 'amount', 'description', 'account', 'related_account']
        read_only_fields = ['transaction_id', 'date']

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']