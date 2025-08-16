from rest_framework_simplejwt import views as jwt_views
from django.urls import path
from .views import *


urlpatterns = [
    path('api/token/', jwt_views.TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', jwt_views.TokenRefreshView.as_view(), name='token_refresh'),
    path('',index, name = 'index'),
    path('login/', LoginAPIView.as_view(), name='user-login'),
    path('bank-details/', BankAPIView.as_view(), name='bank-details'),
    path('bank-details/<int:pk>/', BankAPIView.as_view(), name='bank-update'),
    path('create-account/', AccountAPIView.as_view(), name='create-account'),
    path('deposit/', DepositAPIView.as_view(), name='deposit-amount'),
    path('withdraw/', WithdrawAPIView.as_view(), name='withdraw-amount'),
    path('transfer/', TransferAPIView.as_view(), name='transfer-amount'),
    path('bank-balance/', CheckBankBalanceAPIView.as_view(), name='bank-balance'),
    path('specific-bank-account/', SpecificAccountAPIView.as_view(), name='specific-bank-account'),
    path('transaction-history/', TransactionHistoryAPIView.as_view(), name='transaction-history'),
    path('account-details-update/<int:pk>/', AccountAPIView.as_view(), name='detail-update'),
    path('activate-customer/<int:customer_id>/', ActivateCustomerAPIView.as_view(), name='activate-customer'),
]
