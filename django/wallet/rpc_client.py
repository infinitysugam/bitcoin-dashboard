# django/wallet/rpc_client.py
from bitcoinrpc.authproxy import AuthServiceProxy
from django.conf import settings

class BitcoinRPC:
    def __init__(self):
        cfg = settings.BITCOIN_RPC
        # embed RPC creds in the URL:
        url = f"http://{cfg['USER']}:{cfg['PASSWORD']}@{cfg['HOST']}:{cfg['PORT']}"
        self.client = AuthServiceProxy(url)

    def get_block_count(self):
        return self.client.getblockcount()
    

    def get_balance(self):
        return self.client.getbalance()

    def list_unspent(self, minconf=1, maxconf=9999999, addresses=None):
        return self.client.listunspent(minconf, maxconf, addresses or [])

# module-level client
bitcoin_rpc = BitcoinRPC()
