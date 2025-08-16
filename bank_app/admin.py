from django.contrib import admin
from .models import *

class BankAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']


admin.site.register(Bank, BankAdmin)

class AccountAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'phone_number', 'address', 'bank', 'aadhar_number', 'balance', 'account_number', 'ifsc_code', 'opening', 'is_active']


admin.site.register(Account, AccountAdmin)

class TransactionHistoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'transaction_id', 'transaction_date', 'transaction_type', 'amount', 'account', 'remarks']


admin.site.register(AccountActivate, TransactionHistoryAdmin)