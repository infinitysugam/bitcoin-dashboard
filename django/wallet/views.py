# django/wallet/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .rpc_client import bitcoin_rpc

@api_view(['GET'])
def health(request):
    """
    Returns basic health info (current block height).
    """
    height = bitcoin_rpc.get_block_count()
    return Response({'block_height': height})


@api_view(['GET'])
def balance(request):
    """
    Returns the wallet's total balance (in BTC), or 502 on RPC error.
    """
    try:
        bal = bitcoin_rpc.get_balance()
    except Exception as e:
        print("RPC error in balance():", e)
        return Response(
            {'error': 'Cannot reach Bitcoin RPC', 'details': str(e)},
            status=502
        )
    return Response({'balance': bal})

@api_view(['GET'])
def utxos(request):
    """
    Returns a list of UTXOs, or 502 on RPC error.
    """
    try:
        utxo_list = bitcoin_rpc.list_unspent()
    except Exception as e:
        print("RPC error in utxos():", e)
        return Response(
            {'error': 'Cannot reach Bitcoin RPC', 'details': str(e)},
            status=502
        )
    return Response(utxo_list)