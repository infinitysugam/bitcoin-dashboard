# django/wallet/urls.py
from django.urls import path
from .views import (
    health, balance, utxos,
    block_info, transaction_info, list_blocks,
    mempool_info, mempool_fees,
    # Transaction-related views
    generate_address, list_addresses, transactions, transaction_details, send,
    # Wallet management
    create_wallet, fund_wallet, mine_blocks
)

urlpatterns = [
    # Node health
    path('health/', health, name='health'),
    
    # Wallet balance endpoints
    path('wallet/balance/', balance, name='wallet-balance'),
    path('wallet/utxos/', utxos, name='wallet-utxos'),
    
    # Wallet management endpoints
    path('wallet/fund/', fund_wallet, name='wallet-fund'),
    path('wallet/create/', create_wallet, name='wallet-create'),
    path('wallet/mine/', mine_blocks, name='wallet-mine'),
    
    # Transaction management endpoints
    path('wallet/addresses/', list_addresses, name='wallet-addresses'),
    path('wallet/addresses/new/', generate_address, name='wallet-new-address'),
    path('wallet/transactions/', transactions, name='wallet-transactions'),
    path('wallet/transactions/<str:txid>/', transaction_details, name='wallet-transaction-details'),
    path('wallet/send/', send, name='wallet-send'),
    
    # Explorer endpoints
    path('explorer/blocks/', list_blocks, name='list-blocks'),
    path('explorer/block/<str:block_hash_or_height>/', block_info, name='block-info'),
    path('explorer/tx/<str:txid>/', transaction_info, name='transaction-info'),
    
    # Mempool endpoints
    path('mempool/info/', mempool_info, name='mempool-info'),
    path('mempool/fees/', mempool_fees, name='mempool-fees'),
]
