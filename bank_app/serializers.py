import re
from rest_framework import serializers
from .models import *
from django.contrib.auth.models import User

class LoginSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)
    class Meta:
        model = User
        fields = ['id', 'email', 'password']

class BankSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bank
        fields = ['id', 'name']

class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['id', 'customer_name', 'phone_number', 'bank','address', 'aadhar_number', 'balance', 'account_number', 'ifsc_code', 'opening', 'is_active']
        read_only_fields = ['account_number', 'ifsc_code']

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        if instance.bank:
            representation['bank'] = instance.bank.name
        else:
            representation['bank'] = None
        return representation

    def validate_customer_name(self, name):
        pattern = r"^[A-Za-z\s]+$"
        if not re.match(pattern, name):
            raise serializers.ValidationError("Customer name contain only alphabets")
        return name

    def validate_phone_number(self, value):
        if len(value) != 10:
            raise serializers.ValidationError("Phone number must contain only integer value.")
        if not value.isdigit():
            raise serializers.ValidationError("Phone number must contain only digits.")
        return value

    def validate_aadhar_number(self, value):
        if len(value) !=12:
            raise serializers.ValidationError("Aadhar number must be contain 12 digits")
        if not value.isdigit():
            raise serializers.ValidationError("Aadhar number must contain only digits.")
        return value

class AccountUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['id', 'customer_name', 'phone_number', 'address']

    def validate_customer_name(self, name):
        pattern = r"^[A-Za-z\s]+$"
        if not re.match(pattern, name):
            raise serializers.ValidationError("Customer name contain only alphabets")
        return name

class DepositSerializer(serializers.ModelSerializer):
    account_number = serializers.IntegerField()
    ifsc_code = serializers.CharField(max_length=10)
    amount = serializers.FloatField()
    class Meta:
        model = Account
        fields = ['id', 'account_number', 'ifsc_code', 'amount']

    def validate(self, attrs):
        account_number = attrs.get('account_number')
        ifsc_code = attrs.get('ifsc_code')
        if not Account.objects.filter(account_number = account_number):
            raise serializers.ValidationError({"account_number": "Invalid Account Number"})
        if Account.objects.filter(ifsc_code=ifsc_code).exists() is False:
            raise serializers.ValidationError({"ifsc_code": "Invalid IFSC Code"})
        return attrs

class SpecificAccountSerializer(serializers.ModelSerializer):
    account_number = serializers.IntegerField(required=True)
    class Meta:
        model = Account
        fields = ['account_number']

class BankBalanceSerializer(serializers.ModelSerializer):
    account_number = serializers.IntegerField(required=True)
    class Meta:
        model = Account
        fields = ['account_number']

class TransferSerializer(serializers.Serializer):
    from_account_number = serializers.IntegerField()
    to_account_number = serializers.IntegerField()
    amount = serializers.FloatField()

    def validate(self, attrs):
        from_account_number= attrs.get('from_account_number')
        to_account_number= attrs.get('to_account_number')
        if not Account.objects.filter(account_number=from_account_number):
            raise serializers.ValidationError({"from_account_number": "Invalid Account Number"})
        if Account.objects.filter(account_number=to_account_number).exists() is False:
            raise serializers.ValidationError({"to_account_number": "Invalid Account Number"})
        return attrs

class TransactionDataSerializer(AccountSerializer):
    class Meta:
        model = Account
        fields = ['id', 'customer_name', 'bank','address', 'account_number']

class TransactionHistorySerializer(serializers.ModelSerializer):
    to_account = serializers.SerializerMethodField()
    from_accounts = AccountSerializer()

    class Meta:
        model = AccountActivate
        fields = ['id', 'transaction_id', 'to_account', 'from_accounts', 'transaction_date', 'transaction_type', 'amount']

    def get_to_account(self, instance):
        return instance.to_accounts.account_number if instance.to_accounts else None

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        try:
            representation.get('from_accounts', {}).pop("balance", None)
        except Exception as e:
            print(f"{e}")

        return representation






