import django_filters
from .models import AccountActivate
from django.db.models import Q

class AccountActivateFilter(django_filters.FilterSet):
    transaction_id = django_filters.NumberFilter(field_name="transaction_id")
    account_number = django_filters.NumberFilter(field_name="account__account_number")
    q = django_filters.CharFilter(method="search_data")

    def search_data(self, queryset, name,  value):
        print(name)
        return queryset.filter(
            Q(transaction_id__icontains=value) | Q(account__account_number__icontains=value) | Q(from_accounts=value) | Q(to_accounts=value)
        )
    class Meta:
        model = AccountActivate
        fields = ['transaction_id', 'account_number', "q"]