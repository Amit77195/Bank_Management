# import requests
#
# def convert_to_jordanian(currency_code, amount):
#     try:
#         url = f"https://v6.exchangerate-api.com/v6/4c2b449d7d0eb05191fd9a51/latest/{currency_code}"
#         response = requests.get(url)
#
#         if response.status_code == 200:
#             data = response.json()
#             if "conversion_rates" in data and "JOD" in data["conversion_rates"]:
#                 conversion_rate = data["conversion_rates"]["JOD"]
#                 converted_amount = amount * conversion_rate
#                 return f"{amount} {currency_code} = {converted_amount:.2f} JOD"
#             else:
#                 return "Jordanian conversion rate not found."
#         else:
#             return "Error fetching exchange rates."
#
#     except requests.exceptions.RequestException as e:
#         return f"API Error: {e}"
#
# currency = input("Enter currency code to convert into Jordanian: ").upper()
# amount = float(input("Enter amount: "))
#
# result = convert_to_jordanian(currency, amount)
# print(result)


# def convert_currency(currency, amount):
#     currency = currency.upper()
#
#     if currency not in ["SR", "JD", "JOD"]:
#         return "Alert: Country not supported"
#
#     if currency in ["JD", "JOD"]:
#         return amount
#
#     if currency == "SR":
#         jod_amount = amount * 0.19
#         return f"JOD {jod_amount:.2f}"
#
#
# print(convert_currency("SR", 100))
# print(convert_currency("jd", 50))
# print(convert_currency("inr", 100))
