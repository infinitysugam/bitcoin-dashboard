from btc_dashboard.celery import app
from .rpc_client import bitcoin_rpc
from celery.utils.log import get_task_logger
from django.core.cache import cache
import time

logger = get_task_logger(__name__)

# Cache keys
MEMPOOL_INFO_CACHE_KEY = 'mempool_info'
FEE_ESTIMATES_CACHE_KEY = 'fee_estimates'
MEMPOOL_HISTORY_CACHE_KEY = 'mempool_history'
FEE_HISTORY_CACHE_KEY = 'fee_history'

# Maximum history entries to keep
MAX_HISTORY_ENTRIES = 144  # Keep ~24 hours assuming 10-minute block time

@app.task
def update_mempool_info():
    """
    Update mempool info in cache.
    """
    try:
        mempool_info = bitcoin_rpc.get_mempool_info()
        timestamp = int(time.time())
        
        # Update current mempool info
        cache.set(MEMPOOL_INFO_CACHE_KEY, mempool_info)
        
        # Update time series data
        history = cache.get(MEMPOOL_HISTORY_CACHE_KEY, [])
        history.append({
            'timestamp': timestamp,
            'size': mempool_info.get('size', 0),
            'bytes': mempool_info.get('bytes', 0),
            'usage': mempool_info.get('usage', 0)
        })
        
        # Limit history size
        if len(history) > MAX_HISTORY_ENTRIES:
            history = history[-MAX_HISTORY_ENTRIES:]
            
        cache.set(MEMPOOL_HISTORY_CACHE_KEY, history)
        
        logger.info(f"Updated mempool info: {mempool_info['size']} txs, {mempool_info['bytes']} bytes")
        return True
    except Exception as e:
        logger.error(f"Failed to update mempool info: {e}")
        return False

@app.task
def update_fee_estimates():
    """
    Update fee estimates in cache.
    """
    try:
        fees = bitcoin_rpc.get_mempool_fees()
        timestamp = int(time.time())
        
        # Update current fee estimates
        cache.set(FEE_ESTIMATES_CACHE_KEY, fees)
        
        # Update time series data
        history = cache.get(FEE_HISTORY_CACHE_KEY, [])
        entry = {'timestamp': timestamp}
        
        # Extract fee rates for history
        for key, value in fees.items():
            if 'feerate' in value:
                entry[key] = value['feerate']
            else:
                entry[key] = None
                
        history.append(entry)
        
        # Limit history size
        if len(history) > MAX_HISTORY_ENTRIES:
            history = history[-MAX_HISTORY_ENTRIES:]
            
        cache.set(FEE_HISTORY_CACHE_KEY, history)
        
        logger.info(f"Updated fee estimates")
        return True
    except Exception as e:
        logger.error(f"Failed to update fee estimates: {e}")
        return False
