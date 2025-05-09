# django/wallet/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .rpc_client import bitcoin_rpc

@api_view(['GET'])
def health(request):
    """
    Returns comprehensive Bitcoin node health information.
    """
    try:
        # Get data from multiple RPC endpoints
        height = bitcoin_rpc.get_block_count()
        network_info = bitcoin_rpc.get_network_info()
        blockchain_info = bitcoin_rpc.get_blockchain_info()
        mempool_info = bitcoin_rpc.get_mempool_info()
        uptime_seconds = bitcoin_rpc.get_node_uptime()
        
        # Format uptime in a more readable way
        uptime_days = uptime_seconds // 86400  # seconds in a day
        uptime_hours = (uptime_seconds % 86400) // 3600
        uptime_minutes = (uptime_seconds % 3600) // 60
        
        # Build a comprehensive response
        return Response({
            # Basic info for backwards compatibility
            'block_height': height,
            'online': network_info.get('networkactive', False),
            'connections': network_info.get('connections', 0),
            
            # Node status
            'status': {
                'online': network_info.get('networkactive', False),
                'uptime': {
                    'seconds': uptime_seconds,
                    'formatted': f"{uptime_days}d {uptime_hours}h {uptime_minutes}m",
                },
                'connections': network_info.get('connections', 0),
                'inbound_connections': network_info.get('connections_in', 0),
                'outbound_connections': network_info.get('connections_out', 0),
                'version': network_info.get('version', ''),
                'subversion': network_info.get('subversion', ''),
            },
            
            # Blockchain status
            'blockchain': {
                'chain': blockchain_info.get('chain', 'unknown'),  # mainnet, testnet, regtest
                'blocks': height,
                'headers': blockchain_info.get('headers', 0),
                'difficulty': blockchain_info.get('difficulty', 0),
                'verification_progress': blockchain_info.get('verificationprogress', 0),
                'size_on_disk': blockchain_info.get('size_on_disk', 0),
                'pruned': blockchain_info.get('pruned', False),
            },
            
            # Mempool stats
            'mempool': {
                'tx_count': mempool_info.get('size', 0),
                'bytes': mempool_info.get('bytes', 0),
                'usage': mempool_info.get('usage', 0),
                'max_mempool': mempool_info.get('maxmempool', 0),
            },
            
            # Network rules
            'network_alerts': blockchain_info.get('warnings', ''),
        })
    except Exception as e:
        print("RPC error in health():", e)
        return Response(
            {'error': 'Cannot reach Bitcoin RPC', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def balance(request):
    """
    Returns the wallet's total balance and individual wallet balances (in BTC), or 502 on RPC error.
    """
    try:
        wallets = bitcoin_rpc.list_wallets()
        wallet_balances = []
        total_balance = 0

        for wallet_name in wallets:
            try:
                bal = bitcoin_rpc.get_balance_for_wallet(wallet_name)
                wallet_balances.append({'name': wallet_name, 'balance': bal})
                total_balance += bal
            except Exception as wallet_err:
                print(f"Error getting balance for wallet {wallet_name}:", wallet_err)
                wallet_balances.append({'name': wallet_name, 'balance': 0, 'error': str(wallet_err)})

        return Response({
            'total_balance': total_balance,
            'wallets': wallet_balances
        })
    except Exception as e:
        print("RPC error in balance():", e)
        return Response(
            {'error': 'Cannot reach Bitcoin RPC', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def utxos(request):
    """
    Returns a list of UTXOs, or 502 on RPC error.
    """
    try:
        wallets = bitcoin_rpc.list_wallets()
        wallet_utxos = {}
        total_utxos = []
        
        for wallet_name in wallets:
            try:
                wallet_utxo_list = bitcoin_rpc.list_unspent_for_wallet(wallet_name)
                # Add the wallet name to each UTXO
                for utxo in wallet_utxo_list:
                    utxo['wallet'] = wallet_name
                    total_utxos.append(utxo)
                
                wallet_utxos[wallet_name] = wallet_utxo_list
            except Exception as wallet_err:
                print(f"Error getting UTXOs for wallet {wallet_name}:", wallet_err)
                wallet_utxos[wallet_name] = []
        
        return Response({
            'wallets': wallet_utxos,
            'utxos': total_utxos
        })
    except Exception as e:
        print("RPC error in utxos():", e)
        return Response(
            {'error': 'Cannot reach Bitcoin RPC', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )


# Explorer views
@api_view(['GET'])
def list_blocks(request):
    """
    Returns a list of recent blocks for the block explorer visualization.
    """
    try:
        # Get count parameter, default to 10 blocks
        count = min(int(request.query_params.get('count', 10)), 1000)
        
        # Get the current block count
        block_count = bitcoin_rpc.get_block_count()
        
        # Get the blocks
        blocks = []
        for height in range(block_count, max(block_count - count, 0), -1):
            try:
                # Get block hash
                block_hash = bitcoin_rpc.get_block_hash(height)
                
                # Get block details
                block = bitcoin_rpc.get_block(block_hash)
                
                # Only include essential fields for the visualization
                blocks.append({
                    'hash': block['hash'],
                    'height': block['height'],
                    'time': block['time'],
                    'tx': block['tx'],  # Just the transaction IDs
                    'size': block['size'],
                })
            except Exception as e:
                print(f"Error fetching block at height {height}:", e)
                continue
        
        return Response({
            'current_height': block_count,
            'blocks': blocks
        })
    except Exception as e:
        print("RPC error in list_blocks():", e)
        return Response(
            {'error': 'Failed to retrieve blocks', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def block_info(request, block_hash_or_height):
    """
    Returns detailed information about a specific block.
    """
    try:
        block_data = bitcoin_rpc.get_block(block_hash_or_height)
        return Response(block_data)
    except Exception as e:
        print(f"RPC error in block_info({block_hash_or_height}):", e)
        return Response(
            {'error': 'Block lookup failed', 'details': str(e)}, 
            status=status.HTTP_404_NOT_FOUND if 'not found' in str(e).lower() else status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def transaction_info(request, txid):
    """
    Returns detailed information about a specific transaction.
    Uses a smarter lookup that can find transactions in any wallet.
    """
    try:
        # Get wallet name from query parameter if provided
        wallet = request.query_params.get('wallet', None)
        
        # Use the new find_transaction method that searches both wallet and blockchain
        tx_data = bitcoin_rpc.find_transaction(txid, wallet_name=wallet)
        return Response(tx_data)
    except Exception as e:
        print(f"RPC error in transaction_info({txid}):", e)
        return Response(
            {'error': 'Transaction lookup failed', 'details': str(e)},
            status=status.HTTP_404_NOT_FOUND if 'not found' in str(e).lower() else status.HTTP_502_BAD_GATEWAY
        )

# Mempool views
@api_view(['GET'])
def mempool_info(request):
    """
    Returns information about the node's mempool.
    """
    try:
        info = bitcoin_rpc.get_mempool_info()
        return Response(info)
    except Exception as e:
        print("RPC error in mempool_info():", e)
        return Response(
            {'error': 'Mempool info fetch failed', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

# Fee estimate functionality has been removed

# Wallet management views

@api_view(['POST'])
def mine_blocks(request):
    """
    Mine a specified number of blocks using a chosen wallet (regtest only).
    This is useful for confirming transactions in test environments.
    """
    try:
        wallet = request.data.get('wallet')
        blocks = int(request.data.get('blocks', 1))
        
        if not wallet:
            return Response(
                {'error': 'Wallet name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Cap the number of blocks to prevent abuse
        if blocks > 10:
            blocks = 10
        elif blocks < 1:
            blocks = 1
            
        # Mine the blocks
        block_hashes = bitcoin_rpc.generate_blocks(wallet, blocks)
        
        return Response({
            'message': f'Successfully mined {blocks} new block(s)',
            'blocks': blocks,
            'hashes': block_hashes
        })
    except Exception as e:
        print(f"Error mining blocks: {str(e)}")
        return Response(
            {'error': f'Failed to mine blocks: {str(e)}'},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['POST'])
def fund_wallet(request):
    """
    Fund a wallet by mining (regtest) or returning a faucet link (testnet).
    """
    try:
        wallet_name = request.data.get('wallet_name')
        nblocks = int(request.data.get('nblocks', 1))
        if not wallet_name:
            return Response({'error': 'Wallet name is required'}, status=status.HTTP_400_BAD_REQUEST)

        info = bitcoin_rpc.get_blockchain_info()
        network = info.get('chain', 'main')
        if network == 'regtest':
            # In regtest, coinbase rewards need 100 confirmations to mature
            # So we mine at least 101 blocks to ensure the funds are spendable
            min_blocks = 101 if nblocks < 101 else nblocks
            mined_blocks = bitcoin_rpc.generate_blocks(wallet_name, min_blocks)
            return Response({
                'network': 'regtest', 
                'mined_blocks': mined_blocks, 
                'message': f'Mined {min_blocks} blocks to wallet {wallet_name}.'
            })
        elif network == 'test':
            # Generate a new address for the wallet and return a faucet link
            address = bitcoin_rpc.get_wallet_client(wallet_name).getnewaddress()
            faucet_url = f'https://testnet-faucet.mempool.co/?address={address}'
            return Response({'network': 'testnet', 'address': address, 'faucet_url': faucet_url, 'message': 'Use a testnet faucet to fund this address.'})
        else:
            return Response({'error': 'Funding is only supported on regtest or testnet.'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        print('Error in fund_wallet:', e)
        return Response({'error': 'Failed to fund wallet', 'details': str(e)}, status=status.HTTP_502_BAD_GATEWAY)

@api_view(['POST'])
def create_wallet(request):
    """
    Create a new Bitcoin wallet.
    """
    try:
        wallet_name = request.data.get('name')
        
        # Validate required parameters
        if not wallet_name:
            return Response(
                {'error': 'Wallet name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create the wallet
        disable_private_keys = request.data.get('disable_private_keys', False)
        blank = request.data.get('blank', False)
        
        result = bitcoin_rpc.create_wallet(wallet_name, disable_private_keys, blank)
        
        return Response({
            'name': wallet_name,
            'result': result,
            'message': f'Wallet {wallet_name} created successfully'
        })
    except Exception as e:
        print("RPC error in create_wallet():", e)
        return Response(
            {'error': 'Failed to create wallet', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

# Transaction and address management views
@api_view(['POST'])
def generate_address(request):
    """
    Generate a new Bitcoin address for a specific wallet.
    """
    try:
        # Get required parameters
        label = request.data.get('label', '')
        wallet_name = request.data.get('wallet')
        address_type = request.data.get('address_type', 'legacy')
        
        # Validate wallet parameter
        if not wallet_name:
            return Response(
                {'error': 'Wallet name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate address_type parameter
        valid_types = ['legacy', 'p2sh-segwit', 'bech32']
        if address_type not in valid_types:
            return Response(
                {'error': f'Invalid address type. Must be one of: {valid_types}'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        # Generate new address for the specific wallet
        try:
            new_address = bitcoin_rpc.get_new_address(wallet_name, label, address_type)
            return Response({'address': new_address, 'wallet': wallet_name})
        except Exception as wallet_err:
            print(f"Error generating address for wallet {wallet_name}:", wallet_err)
            return Response(
                {'error': f'Failed to generate address for wallet {wallet_name}', 'details': str(wallet_err)},
                status=status.HTTP_502_BAD_GATEWAY
            )
    except Exception as e:
        print("RPC error in generate_address():", e)
        return Response(
            {'error': 'Failed to generate address', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def list_addresses(request):
    """
    List receiving addresses and their balances for all wallets or a specific wallet.
    """
    try:
        # Get wallet name from query params if provided, otherwise list addresses for all wallets
        wallet_name = request.query_params.get('wallet', None)
        
        if wallet_name:
            # Get addresses for a specific wallet
            try:
                addresses = bitcoin_rpc.list_received_by_address(wallet_name, 0, True)
                return Response({'wallet': wallet_name, 'addresses': addresses})
            except Exception as wallet_err:
                print(f"Error getting addresses for wallet {wallet_name}:", wallet_err)
                return Response(
                    {'error': f'Failed to list addresses for wallet {wallet_name}', 'details': str(wallet_err)},
                    status=status.HTTP_502_BAD_GATEWAY
                )
        else:
            # Get all wallets and their addresses
            wallets = bitcoin_rpc.list_wallets()
            all_addresses = []
            wallet_addresses = {}
            
            for wallet in wallets:
                try:
                    addresses = bitcoin_rpc.list_received_by_address(wallet, 0, True)
                    
                    # Add wallet name to each address
                    for addr in addresses:
                        addr['wallet'] = wallet
                        all_addresses.append(addr)
                    
                    wallet_addresses[wallet] = addresses
                except Exception as wallet_err:
                    print(f"Error getting addresses for wallet {wallet}:", wallet_err)
                    wallet_addresses[wallet] = []
            
            return Response({
                'wallets': wallet_addresses,
                'addresses': all_addresses
            })
    except Exception as e:
        print("RPC error in list_addresses():", e)
        return Response(
            {'error': 'Failed to list addresses', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def transactions(request):
    """
    List recent transactions for a specific wallet or all wallets.
    """
    try:
        wallet_name = request.query_params.get('wallet')
        count = int(request.query_params.get('count', 10))
        skip = int(request.query_params.get('skip', 0))
        
        # Add some reasonable limits
        count = min(count, 100)  # Don't allow fetching too many at once
        
        if not wallet_name:
            # Get transactions from all wallets
            wallets = bitcoin_rpc.list_wallets()
            all_transactions = []
            
            for wallet in wallets:
                try:
                    txs = bitcoin_rpc.list_transactions_for_wallet(wallet, count, skip)
                    for tx in txs:
                        tx['wallet'] = wallet
                    all_transactions.extend(txs)
                except Exception as wallet_err:
                    print(f"Error getting transactions for wallet {wallet}:", wallet_err)
            
            # Sort by time, newest first
            all_transactions.sort(key=lambda x: x.get('time', 0), reverse=True)
            
            # Limit to count
            all_transactions = all_transactions[:count]
            
            return Response({
                'transactions': all_transactions,
                'count': len(all_transactions),
                'skip': skip
            })
        else:
            # Get transactions for a specific wallet
            transactions = bitcoin_rpc.list_transactions_for_wallet(wallet_name, count, skip)
            return Response({
                'transactions': transactions,
                'count': len(transactions),
                'skip': skip,
                'wallet': wallet_name
            })
    except Exception as e:
        print("RPC error in transactions():", e)
        return Response(
            {'error': 'Failed to list transactions', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['GET'])
def transaction_details(request, txid):
    """
    Get detailed information about a specific transaction.
    """
    try:
        wallet_name = request.query_params.get('wallet')
        
        if not wallet_name:
            # Try to find the transaction in any wallet
            wallets = bitcoin_rpc.list_wallets()
            tx_details = None
            
            for wallet in wallets:
                try:
                    tx_details = bitcoin_rpc.get_transaction_details(wallet, txid)
                    tx_details['wallet'] = wallet
                    break
                except Exception:
                    continue
                    
            if not tx_details:
                return Response({'error': 'Transaction not found'}, status=404)
                
            return Response(tx_details)
        else:
            # Get transaction details from a specific wallet
            try:
                tx_details = bitcoin_rpc.get_transaction_details(wallet_name, txid)
                tx_details['wallet'] = wallet_name
                return Response(tx_details)
            except Exception as e:
                return Response({'error': str(e)}, status=404)
    except Exception as e:
        print("RPC error in transaction_details():", e)
        return Response(
            {'error': 'Failed to get transaction details', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(['POST'])
def send(request):
    """
    Send Bitcoin to a specified address from a specific wallet.
    """
    try:
        wallet = request.data.get('wallet')
        address = request.data.get('address')
        amount = request.data.get('amount')
        comment = request.data.get('comment', '')
        
        # Properly convert subtract_fee to boolean
        subtract_fee_raw = request.data.get('subtract_fee', False)
        if isinstance(subtract_fee_raw, (int, float)):
            subtract_fee = bool(subtract_fee_raw)
        elif isinstance(subtract_fee_raw, str):
            subtract_fee = subtract_fee_raw.lower() in ('true', 'yes', 'y', '1')
        else:
            subtract_fee = bool(subtract_fee_raw)
            
        conf_target = int(request.data.get('conf_target', 3))
        estimate_mode = request.data.get('estimate_mode', 'ECONOMICAL').upper()
        
        # Validate required parameters
        if not wallet:
            return Response(
                {'error': 'Wallet name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        if not address:
            return Response(
                {'error': 'Address is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if amount is None:
            return Response(
                {'error': 'Amount is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            amount = float(amount)
        except ValueError:
            return Response(
                {'error': 'Amount must be a number'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        if amount <= 0:
            return Response(
                {'error': 'Amount must be positive'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate estimate_mode
        valid_modes = ['UNSET', 'ECONOMICAL', 'CONSERVATIVE']
        if estimate_mode not in valid_modes:
            return Response(
                {'error': f'Invalid estimate_mode. Must be one of: {valid_modes}'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        # Send the transaction from the specified wallet
        txid = bitcoin_rpc.send_to_address(
            wallet, address, amount, comment, "", 
            subtract_fee, conf_target, estimate_mode
        )
        
        return Response({
            'txid': txid,
            'message': 'Transaction sent successfully',
            'amount': amount,
            'address': address,
            'wallet': wallet
        })
    except Exception as e:
        print("RPC error in send():", e)
        return Response(
            {'error': 'Failed to send transaction', 'details': str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )