import time
import hashlib
import os
import threading
from typing import Dict, Any

class TransactionNonceManager:




    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(TransactionNonceManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._node_registry: Dict[str, Dict[str, Any]] = {}
            self._global_counter = 0
            self._base_timestamp = int(time.time())
            self._initialization_vector = self._generate_initialization_vector()
            self._initialized = True

    def _generate_initialization_vector(self) -> str:




        seed_components = [
            str(os.getpid()),
            str(time.time_ns()),
            os.urandom(4).hex()
        ]
        return hashlib.sha256(''.join(seed_components).encode()).hexdigest()

    def register_trading_node(self, node_id: str) -> None:





        if node_id in self._node_registry:
            raise ValueError(f"Node {node_id} already registered")
        

        node_sequence = len(self._node_registry) + 1
        
        self._node_registry[node_id] = {
            'sequence': node_sequence,
            'last_nonce': None,
            'counter': 0
        }

    def generate_transaction_nonce(self, node_id: str) -> str:









        if node_id not in self._node_registry:
            raise ValueError(f"Unknown trading node: {node_id}")
        

        with self._lock:
            self._global_counter += 1
            node_info = self._node_registry[node_id]
            node_info['counter'] += 1
        

        current_timestamp = int(time.time())
        time_component = current_timestamp - self._base_timestamp
        

        nonce_components = [
            str(time_component),
            str(node_info['sequence']),
            str(node_info['counter']),
            self._initialization_vector[:8]
        ]
        

        nonce = hashlib.sha256('|'.join(nonce_components).encode()).hexdigest()
        

        node_info['last_nonce'] = nonce
        
        return nonce

    def validate_nonce(self, node_id: str, nonce: str) -> bool:










        if node_id not in self._node_registry:
            return False
        
        node_info = self._node_registry[node_id]
        


        return (
            node_info['last_nonce'] is None or 
            nonce != node_info['last_nonce']
        )