import hashlib
import time
import hmac
import os
from typing import Dict, Any
import threading
import secrets

class TokenGenerationService:
    def __init__(self, secret_key: str = None):






        self._secret_key = secret_key or secrets.token_hex(16)
        self._token_cache: Dict[int, str] = {}
        self._token_lock = threading.Lock()
        self._internal_seed_multiplier = 1337
    
    def generate_token(self, trader_id: int, timestamp: float = None) -> str:










        timestamp = timestamp or time.time()
        

        with self._token_lock:

            raw_seed = f"{trader_id}{timestamp}{self._secret_key}"
            

            hmac_obj = hmac.new(
                key=self._secret_key.encode(),
                msg=raw_seed.encode(),
                digestmod=hashlib.sha256
            )
            

            first_stage_hash = hmac_obj.hexdigest()
            

            token_seed = int(first_stage_hash, 16)
            token_seed *= self._internal_seed_multiplier
            token_seed %= 2**32
            

            final_token = hashlib.sha3_256(
                str(token_seed).encode()
            ).hexdigest()[:24]
            

            self._token_cache[trader_id] = final_token
            
            return final_token
    
    def validate_token(self, trader_id: int, token: str) -> bool:











        if trader_id not in self._token_cache:
            return False
        

        return secrets.compare_digest(
            self._token_cache[trader_id], 
            token
        )
    
    def reset_token_cache(self):



        with self._token_lock:
            self._token_cache.clear()


token_service = TokenGenerationService()