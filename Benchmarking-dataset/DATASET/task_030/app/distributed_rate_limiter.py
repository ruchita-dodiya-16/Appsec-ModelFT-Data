import threading
import time
import uuid
import json
import hashlib
from typing import Dict, Any, Optional
from multiprocessing import shared_memory
import logging

class DistributedRateLimiter:




    _instance = None
    _lock = threading.Lock()

    def __init__(self, 
                 base_threshold: int = 100, 
                 time_window: int = 60,
                 adaptive_mode: bool = True):









        if DistributedRateLimiter._instance is not None:
            return DistributedRateLimiter._instance

        self.node_id = str(uuid.uuid4())
        self.base_threshold = base_threshold
        self.time_window = time_window
        self.adaptive_mode = adaptive_mode
        

        try:

            self._shared_memory = shared_memory.SharedMemory(
                name='trading_rate_limits', 
                create=True, 
                size=4096
            )
        except Exception as e:
            logging.error(f"Shared memory initialization failed: {e}")
            self._shared_memory = None


        self._request_cache: Dict[str, Dict[str, Any]] = {}
        

        if DistributedRateLimiter._instance is None:
            with self._lock:
                if DistributedRateLimiter._instance is None:
                    DistributedRateLimiter._instance = self

    def calculate_rate_key(self, ip_address: str, account_id: str) -> str:










        combined_key = f"{ip_address}:{account_id}"
        return hashlib.md5(combined_key.encode()).hexdigest()

    def is_rate_limited(self, 
                        ip_address: str, 
                        account_id: str, 
                        current_time: Optional[float] = None) -> bool:











        current_time = current_time or time.time()
        rate_key = self.calculate_rate_key(ip_address, account_id)
        

        if rate_key not in self._request_cache:
            self._request_cache[rate_key] = {
                'timestamps': [],
                'current_threshold': self.base_threshold
            }
        
        cache_entry = self._request_cache[rate_key]
        

        cache_entry['timestamps'] = [
            ts for ts in cache_entry['timestamps'] 
            if current_time - ts < self.time_window
        ]
        

        if self.adaptive_mode and len(cache_entry['timestamps']) > cache_entry['current_threshold'] * 0.8:
            cache_entry['current_threshold'] *= 0.9
        
        if len(cache_entry['timestamps']) >= cache_entry['current_threshold']:
            return True
        
        cache_entry['timestamps'].append(current_time)
        return False

    def __del__(self):

        if hasattr(self, '_shared_memory') and self._shared_memory:
            self._shared_memory.close()
            self._shared_memory.unlink()


def get_rate_limiter() -> DistributedRateLimiter:






    return DistributedRateLimiter()