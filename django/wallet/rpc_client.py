# django/wallet/rpc_client.py
from bitcoinrpc.authproxy import AuthServiceProxy
from django.conf import settings

class BitcoinRPC:
    def __init__(self):
        cfg = settings.BITCOIN_RPC
        # embed RPC creds in the URL:
        url = f"http://{cfg['USER']}:{cfg['PASSWORD']}@{cfg['HOST']}:{cfg['PORT']}"
        self.client = AuthServiceProxy(url)

    def get_wallet_client(self, wallet_name):
        """Get a wallet-specific RPC client"""
        cfg = settings.BITCOIN_RPC
        url = f"http://{cfg['USER']}:{cfg['PASSWORD']}@{cfg['HOST']}:{cfg['PORT']}/wallet/{wallet_name}"
        return AuthServiceProxy(url)

    # General blockchain methods (non-wallet specific)
    def get_blockchain_info(self):
        return self.client.getblockchaininfo()

    def get_block_count(self):
        return self.client.getblockcount()
        
    def get_block_hash(self, height):
        """Get the block hash for a given height"""
        return self.client.getblockhash(height)

    def get_network_info(self):
        """Get detailed network information"""
        return self.client.getnetworkinfo()
        
    def get_blockchain_info(self):
        """Get detailed blockchain information"""
        return self.client.getblockchaininfo()
        
    def get_mempool_info(self):
        """Get information about the memory pool"""
        return self.client.getmempoolinfo()
        
    def get_node_uptime(self):
        """Get node uptime in seconds"""
        return self.client.uptime()

    # Wallet listing and creation methods
    def list_wallets(self):
        """Get a list of available wallets"""
        return self.client.listwallets()
        
    def create_wallet(self, wallet_name, disable_private_keys=False, blank=False):
        """Create a new wallet"""
        try:
            # Use positional arguments instead of keyword arguments
            # createwallet params: wallet_name, disable_private_keys, blank
            return self.client.createwallet(
                wallet_name,
                disable_private_keys,
                blank
            )
        except Exception as e:
            raise Exception(f"Failed to create wallet {wallet_name}: {str(e)}")
    
    # Wallet-specific methods
    def get_balance_for_wallet(self, wallet_name):
        """Get balance for a specific wallet"""
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.getbalance()
    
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
        
    def list_received_by_address(self, wallet_name, minconf=1, include_empty=False, include_watchonly=False):
        """Get list of receiving addresses for a specific wallet"""
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.listreceivedbyaddress(minconf, include_empty, include_watchonly)
        
    def get_new_address(self, wallet_name, label='', address_type='legacy'):
        """Generate a new address for a specific wallet"""
        wallet_client = self.get_wallet_client(wallet_name)
        return wallet_client.getnewaddress(label, address_type)

    def generate_blocks(self, wallet_name, nblocks=1):
        """Mine nblocks to a new address in the given wallet (regtest only)"""
        wallet_client = self.get_wallet_client(wallet_name)
        address = wallet_client.getnewaddress()
        return self.client.generatetoaddress(nblocks, address)
    
    def send_to_address(self, wallet_name, address, amount, comment="", comment_to="", 
                      subtract_fee=False, conf_target=3, estimate_mode="ECONOMICAL"):
        """Send Bitcoin to a specific address from a specific wallet using simplified parameters"""
        try:
            # Simply pass to our new specialized method that handles all parameter types correctly
            return self.send_transaction(wallet_name, address, amount, comment, comment_to, subtract_fee)
        except Exception as e:
            # Re-raise with more context
            raise Exception(f"Failed to send to address {address} from wallet {wallet_name}: {str(e)}")
    
    def send_transaction(self, wallet_name, address, amount, comment="", comment_to="", subtract_fee=False):
        """Send a transaction with careful handling of parameter types"""
        try:
            # Convert amount to float
            amount = float(amount)
            
            # Get wallet client
            wallet_client = self.get_wallet_client(wallet_name)
            
            try:
                # First try with simple parameters
                # For JSON-RPC, boolean values need special care
                params = [address, amount]
                
                # Only add comment params if provided
                if comment:
                    params.append(comment)
                    if comment_to:
                        params.append(comment_to)
                        # Only add subtract_fee if we've included the previous parameters
                        if subtract_fee:
                            params.append(True)
                            
                return wallet_client.sendtoaddress(*params)
            except Exception as fee_error:
                # If we get a fee estimation error, try with settxfee first
                if "Fee estimation failed" in str(fee_error):
                    # Set a fixed fee rate of 0.0001 BTC/KB (reasonable for test networks)
                    print("Using fixed fee rate due to fee estimation failure")
                    wallet_client.settxfee(0.0001)
                    # Try sending again
                    return wallet_client.sendtoaddress(*params)
                else:
                    # Re-raise if it's not a fee error
                    raise
            
        except Exception as e:
            raise Exception(f"Send transaction error: {str(e)}")
    
    # Block explorer methods
    def get_block(self, block_hash_or_height, verbosity=2):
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
                
            # Get the block with specified verbosity
            return self.client.getblock(block_hash, verbosity)
        except Exception as e:
            # Re-raise with more context
            raise Exception(f"Failed to get block {block_hash_or_height}: {str(e)}")
            
    def get_transaction(self, txid):
        """Try to get a transaction from the blockchain (requires txindex=1)"""
        try:
            # Get detailed transaction info with verbose=True
            return self.client.getrawtransaction(txid, True)
        except Exception as e:
            raise Exception(f"Failed to get transaction {txid}: {str(e)}")
            
    def get_wallet_transaction(self, wallet_name, txid):
        """Get a transaction from a specific wallet"""
        try:
            wallet_client = self.get_wallet_client(wallet_name)
            return wallet_client.gettransaction(txid)
        except Exception as e:
            raise Exception(f"Failed to get wallet transaction {txid}: {str(e)}")
            
    def find_transaction(self, txid, wallet_name=None):
        """Find a transaction by trying multiple lookup methods"""
        errors = []
        
        # If wallet is specified, try wallet lookup first
        if wallet_name:
            try:
                return self.get_wallet_transaction(wallet_name, txid)
            except Exception as e:
                errors.append(f"Wallet lookup failed: {str(e)}")
        
        # Try all available wallets if not specified
        if not wallet_name:
            try:
                wallets = self.list_wallets()
                for wallet in wallets:
                    try:
                        return self.get_wallet_transaction(wallet, txid)
                    except Exception:
                        # Continue to next wallet
                        pass
            except Exception as e:
                errors.append(f"Multi-wallet lookup failed: {str(e)}")
        
        # Try blockchain lookup (requires txindex=1)
        try:
            return self.get_transaction(txid)
        except Exception as e:
            errors.append(f"Blockchain lookup failed: {str(e)}")
            
        # If all lookups failed, raise a consolidated error
        raise Exception(f"Transaction {txid} not found. Errors: {'; '.join(errors)}")

    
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

# module-level client
bitcoin_rpc = BitcoinRPC()
