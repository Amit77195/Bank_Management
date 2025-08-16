import random
from django.db import models
from django.contrib.auth.models import User


def ifc_code_generator(bank_name):
    remove_spaces = "".join(bank_name.split()).upper()[:4]
    return f"{remove_spaces}{random.randint(100000, 999999)}"

def generate_account_number():
    while True:
        account_number = random.randint(100000000000, 999999999999)
        if not Account.objects.filter(account_number=account_number).exists():
            return account_number

def generate_transaction_id():
    while True:
        transaction_id = random.randint(100000000000, 999999999999)
        if not AccountActivate.objects.filter(transaction_id=transaction_id).exists():
            return transaction_id

class Bank(models.Model):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name

class Account(models.Model):
    customer_name = models.CharField(max_length=200)
    phone_number = models.CharField(unique=True, max_length=10)
    address = models.TextField()
    bank = models.ForeignKey(Bank, on_delete=models.CASCADE)
    aadhar_number = models.CharField(unique=True, max_length=12)
    balance = models.FloatField()
    account_number = models.BigIntegerField(default=generate_account_number, unique=True, editable=False)
    ifsc_code = models.CharField(unique=True, max_length=10, null=True, blank=True, editable=False)
    opening = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.customer_name} ({'Active' if self.is_active else 'Inactive'})"


    def save(self, *args, **kwargs):
        if not self.ifsc_code:
            self.ifsc_code = ifc_code_generator(self.bank.name)
        super().save(*args, **kwargs)

class AccountActivate(models.Model):
    type_choice = (
        ('Deposit', 'Deposit'),
        ('Withdraw', 'Withdraw'),
        ('Debit', 'Debit'),
        ('Credit', 'Credit')
    )

    transaction_id = models.BigIntegerField(default=generate_transaction_id, unique=True, editable=False)
    transaction_date = models.DateTimeField(auto_now_add=True)
    transaction_type = models.CharField(max_length=50, choices=type_choice)
    amount = models.FloatField(null=True)
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    from_accounts = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name="debit_transactions")
    to_accounts = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name="credit_transactions")
    remarks = models.CharField(max_length=200, null=True, blank=True)






















