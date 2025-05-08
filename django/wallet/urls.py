# django/wallet/urls.py
from django.urls import path
from .views import health,balance,utxos

urlpatterns = [
    path('health/', health, name='health'),
    path('wallet/balance/', balance, name='wallet-balance'),
    path('wallet/utxos/', utxos, name='wallet-utxos'),
]
