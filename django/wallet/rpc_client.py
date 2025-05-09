# django/wallet/rpc_client.py
from bitcoinrpc.authproxy import AuthServiceProxy
from django.conf import settings

class BitcoinRPC:
    def get_blockchain_info(self):
        return self.client.getblockchaininfo()

    def generate_blocks(self, wallet_name, nblocks=1):
        """Mine nblocks to a new address in the given wallet (regtest only)"""
        wallet_client = self.get_wallet_client(wallet_name)
        address = wallet_client.getnewaddress()
        return self.client.generatetoaddress(nblocks, address)

    def get_wallet_client(self, wallet_name):
        cfg = settings.BITCOIN_RPC
        url = f"http://{cfg['USER']}:{cfg['PASSWORD']}@{cfg['HOST']}:{cfg['PORT']}/wallet/{wallet_name}"
        return AuthServiceProxy(url)

    def get_balance_for_wallet(self, wallet_name):
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.getbalance()


    def __init__(self):
        cfg = settings.BITCOIN_RPC
        # embed RPC creds in the URL:
        url = f"http://{cfg['USER']}:{cfg['PASSWORD']}@{cfg['HOST']}:{cfg['PORT']}"
        self.client = AuthServiceProxy(url)

    def get_block_count(self):
        return self.client.getblockcount()
        
    def get_block_hash(self, height):
        """Get the block hash for a given height"""
        return self.client.getblockhash(height)
        
    def get_block(self, block_hash, verbosity=1):
        """Get block data by hash with given verbosity"""
        return self.client.getblock(block_hash, verbosity)


    def get_network_info(self):
        return self.client.getnetworkinfo()
        
    def list_wallets(self):
        """Get a list of available wallets"""
        return self.client.listwallets()
        
    def create_wallet(self, wallet_name, disable_private_keys=False, blank=False):
        """Create a new wallet"""
        try:
            return self.client.createwallet(
                wallet_name=wallet_name,
                disable_private_keys=disable_private_keys,
                blank=blank
            )
        except Exception as e:
            raise Exception(f"Failed to create wallet {wallet_name}: {str(e)}")
    
    def get_balance(self):
        return self.client.getbalance()

    def list_unspent(self, minconf=1, maxconf=9999999, addresses=None):
        return self.client.listunspent(minconf, maxconf, addresses or [])
    
    def list_unspent_for_wallet(self, wallet_name, minconf=1, maxconf=9999999, addresses=None):
        """Get UTXOs for a specific wallet"""
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.listunspent(minconf, maxconf, addresses or [])
        
    def list_transactions_for_wallet(self, wallet_name, count=10, skip=0, include_watchonly=False):
        """Get transaction history for a specific wallet"""
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.listtransactions("*", count, skip, include_watchonly)
        
    def get_transaction_details(self, wallet_name, txid):
        """Get detailed information about a transaction"""
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.gettransaction(txid)
    
    # Block explorer methods
    def get_block(self, block_hash_or_height):
        # Handle both block hash and height
        try:
            # Try to process as block height (integer)
            if isinstance(block_hash_or_height, str) and block_hash_or_height.isdigit():
                block_hash_or_height = int(block_hash_or_height)
            
            if isinstance(block_hash_or_height, int):
                # Get block hash first
                block_hash = self.client.getblockhash(block_hash_or_height)
            else:
                # Assuming it's already a block hash
                block_hash = block_hash_or_height
                
            # Get the block with verbose=2 for detailed tx data
            return self.client.getblock(block_hash, 2)
        except Exception as e:
            # Re-raise with more context
            raise Exception(f"Failed to get block {block_hash_or_height}: {str(e)}")
            
    def get_transaction(self, txid):
        try:
            # Get detailed transaction info with verbose=True
            return self.client.getrawtransaction(txid, True)
        except Exception as e:
            raise Exception(f"Failed to get transaction {txid}: {str(e)}")
    
    # Mempool methods
    def get_mempool_info(self):
        return self.client.getmempoolinfo()
    
    def estimate_fee(self, conf_target=2):
        # Gets fee estimate in BTC/kB for confirmation within conf_target blocks
        return self.client.estimatesmartfee(conf_target)
    
    def get_mempool_fees(self):
        # Get fee ranges for different confirmation targets
        targets = [1, 2, 3, 6, 12, 24]
        return {
            f"{target}_blocks": self.estimate_fee(target)
            for target in targets
        }
    
    def get_raw_mempool(self, verbose=False):
        # Get detailed mempool contents (can be large)
        return self.client.getrawmempool(verbose)
    
    # Wallet transaction methods
    def get_new_address(self, label="", address_type="legacy"):
        """Generate a new Bitcoin address."""
        return self.client.getnewaddress(label, address_type)
    
    def list_received_by_address(self, minconf=1, include_empty=False, include_watchonly=False):
        """List balances by receiving address."""
        return self.client.listreceivedbyaddress(minconf, include_empty, include_watchonly)
    
    def list_transactions(self, count=10, skip=0, include_watchonly=False):
        """List recent transactions."""
        return self.client.listtransactions("*", count, skip, include_watchonly)
    
    def send_to_address(self, address, amount, comment="", comment_to="", 
                      subtract_fee=False, conf_target=3, estimate_mode="ECONOMICAL"):
        """Send Bitcoin to a specific address."""
        try:
            return self.client.sendtoaddress(
                address, amount, comment, comment_to, 
                subtract_fee, conf_target, estimate_mode
            )
        except Exception as e:
            # Re-raise with more context
            raise Exception(f"Failed to send to address {address}: {str(e)}")
    
    def create_wallet(self, wallet_name, disable_private_keys=False, blank=False):
        """Create a new wallet."""
        try:
            return self.client.createwallet(wallet_name, disable_private_keys, blank)
        except Exception as e:
            # Re-raise with more context
            raise Exception(f"Failed to create wallet {wallet_name}: {str(e)}")
    
    def list_wallets(self):
        """List available wallets."""
        return self.client.listwallets()

# module-level client
bitcoin_rpc = BitcoinRPC()
