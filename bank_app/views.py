from http.client import HTTPResponse

from .serializers import *
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import *
from .filters import AccountActivateFilter
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.http import HttpResponse


def index(request):
    return HttpResponse("<h2>Bank management system API</h2>")

class LoginAPIView(APIView):

   def post(self, request):
       serializer = LoginSerializer(data=request.data)
       if serializer.is_valid(raise_exception=True):
           email = serializer.validated_data['email']
           password = serializer.validated_data['password']
           try:
               user = User.objects.get(email=email)
               if not user.check_password(password):
                   return Response({"error": "Invalid password"}, status=status.HTTP_400_BAD_REQUEST)
               refresh = RefreshToken.for_user(user)
               return Response({"message": "User  login successfully", "refresh": str(refresh), 'access': str(refresh.access_token)}, status=status.HTTP_200_OK)
           except User.DoesNotExist:
               return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)
       return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BankAPIView(APIView):

    def get(self, request):
        bank_name = Bank.objects.all()
        serializer = BankSerializer(bank_name, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        bank_name = request.data.get("name")
        if Bank.objects.filter(name=bank_name).exists():
            return Response({"message": "This bank is already registered!"}, status=status.HTTP_409_CONFLICT)

        serializer = BankSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response({"message": "Bank created successfully."}, status=status.HTTP_201_CREATED)

    def patch(self, request, *args, **kwargs):
        bank_id = kwargs.get("pk")
        if not bank_id:
            return Response({"bank_id": "Bank ID is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            bank = Bank.objects.get(id=bank_id)
        except Bank.DoesNotExist:
            return Response({"message": "Bank not found!"}, status=status.HTTP_404_NOT_FOUND)

        serializer = BankSerializer(bank, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response({"message": "Bank updated successfully.", "data": serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AccountAPIView(APIView):

    def get(self, request):
        accounts = Account.objects.all().order_by('-opening')
        serializer = AccountSerializer(accounts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = AccountSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            try:
                serializer.save()
                return Response({"message": "Account created successfully, But inactive by default"}, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, *args, **kwargs):
        customer_id = kwargs.get("pk")
        if not customer_id:
            return Response({"customer_id": "Customer ID is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            account = Account.objects.get(id=customer_id)
        except Account.DoesNotExist:
            return Response({"message": "Customer not found!"}, status=status.HTTP_404_NOT_FOUND)


        serializer = AccountUpdateSerializer(account, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response({"message": "Customer updated successfully.", "data": serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ActivateCustomerAPIView(APIView):

    def get(self, request, customer_id):
        try:
            customer = Account.objects.get(id=customer_id)
            return Response({"is_active": customer.is_active}, status=status.HTTP_200_OK)
        except Account.DoesNotExist:
            return Response({"error": "Customer not found."}, status=status.HTTP_404_NOT_FOUND)

    def patch(self, request, customer_id):
        try:
            customer = Account.objects.get(id = customer_id)
            customer.is_active = not customer.is_active
            customer.save()
            status_text = "activated" if customer.is_active else "deactivated"
            return Response({"message": f"Customer {status_text} successfully."}, status=status.HTTP_200_OK)
        except Account.DoesNotExist:
            return Response({"error": "Customer not found."}, status=status.HTTP_404_NOT_FOUND)

class DepositAPIView(APIView):

    def post(self, request, *args, **kwargs):
        serializer = DepositSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            account_number = serializer.validated_data['account_number']
            ifsc_code = serializer.validated_data['ifsc_code']
            amount = serializer.validated_data['amount']
            try:
               account = Account.objects.get(account_number=account_number, ifsc_code=ifsc_code)
               account.balance+=float(amount)
               account.save()
               AccountActivate.objects.create(transaction_type="Deposit", amount=amount, account=account)
               return Response({"message": "Amount deposit successfully.", "Balance" : account.balance}, status=status.HTTP_200_OK)
            except Account.DoesNotExist:
               return Response({"message": "Bank account not found"}, status=status.HTTP_404_NOT_FOUND)

class WithdrawAPIView(APIView):

    def post(self, request):
        serializer = DepositSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            account_number = serializer.validated_data['account_number']
            ifsc_code = serializer.validated_data['ifsc_code']
            amount = serializer.validated_data['amount']
            try:
                account = Account.objects.get(account_number=account_number, ifsc_code=ifsc_code)
                if amount > account.balance:
                  return Response({"message": "Insufficient bank balance."}, status=status.HTTP_400_BAD_REQUEST)
                account.balance -=float(amount)
                account.save()
                AccountActivate.objects.create(transaction_type="Withdraw", amount=amount, account=account)
                return Response({"message": "Amount withdraw successfully.", "Balance" : account.balance},status=status.HTTP_200_OK)
            except Account.DoesNotExist:
                return Response({"message": "Account not found"}, status=status.HTTP_400_BAD_REQUEST)

class SpecificAccountAPIView(APIView):
    def get(self, request, *args, **kwargs):
        account_id = request.query_params.get('id')
        account_number = request.query_params.get('account_number')
        if account_id:
            try:
                account = Account.objects.get(id=account_id)
                serializer = SpecificAccountSerializer(account)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Account.DoesNotExist:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)
        elif account_number:
            try:
                account = Account.objects.get(account_number=account_number)
                serializer = SpecificAccountSerializer(account)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Account.DoesNotExist:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            accounts = Account.objects.all()
            serializer = SpecificAccountSerializer(accounts, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = SpecificAccountSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            account_number = serializer.validated_data['account_number']
            try:
                account = Account.objects.get(account_number=account_number)
                serializer = AccountSerializer(account).data
                return Response(serializer, status=status.HTTP_200_OK)
            except Account.DoesNotExist:
                return Response({"message": "Invalid bank account"}, status=status.HTTP_400_BAD_REQUEST)

class CheckBankBalanceAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = BankBalanceSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            account_number = serializer.validated_data['account_number']
            try:
                account = Account.objects.get(account_number=account_number)
                return Response({'Balance' : account.balance}, status=status.HTTP_200_OK)
            except Account.DoesNotExist:
                return Response({"message": "Invalid account number"}, status=status.HTTP_400_BAD_REQUEST)

class TransferAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TransferSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            from_account_number = serializer.validated_data['from_account_number']
            to_account_number = serializer.validated_data['to_account_number']
            amount = serializer.validated_data['amount']

            try:
                from_account = Account.objects.get(account_number=from_account_number)
                to_account = Account.objects.get(account_number=to_account_number)

                if not from_account.is_active or not to_account.is_active:
                    return Response({"message": "Transaction Fail because accounts are inactive"}, status=status.HTTP_400_BAD_REQUEST)

                if from_account.balance < amount:
                    return Response({"message": "Insufficient bank balance!!"}, status=status.HTTP_400_BAD_REQUEST)

                from_account.balance -= float(amount)
                from_account.save()

                to_account.balance += float(amount)
                to_account.save()

                AccountActivate.objects.create(transaction_type="Debit",
                    amount=amount,
                    account=from_account,
                    from_accounts=from_account,
                    to_accounts=to_account
                )
                AccountActivate.objects.create(
                    transaction_type="Credit",
                    amount=amount,
                    account=to_account,
                    from_accounts=from_account,
                    to_accounts=to_account
                )

                return Response({"message": "Transaction successfully completed"}, status=status.HTTP_200_OK)

            except Account.DoesNotExist:
                return Response({"message": "Account not Found"}, status=status.HTTP_400_BAD_REQUEST)

class TransactionHistoryAPIView(APIView):
    filterset_class = AccountActivateFilter

    def get(self, request):
        try:
            search_query = request.GET.get("q", "").strip()
            queryset = AccountActivate.objects.all().order_by('-transaction_date')
            accounts = AccountActivateFilter({"q": search_query}, queryset=queryset).qs
            serializer = TransactionHistorySerializer(accounts, many=True)
            return Response({"message": "Transaction data fetched successfully","status": True,"data": serializer.data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"message": "error during transaction","status": False,"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)





