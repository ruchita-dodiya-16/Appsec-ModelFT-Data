import uuid
import threading
import logging
from typing import Dict, Any, List
from transaction_nonce_manager import TransactionNonceManager

class TradingNodeOrchestrator:



    def __init__(self, num_nodes: int = 5):
        self._nonce_manager = TransactionNonceManager()
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._transaction_queue: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        self._initialize_trading_nodes(num_nodes)

    def _initialize_trading_nodes(self, num_nodes: int) -> None:





        for i in range(1, num_nodes + 1):

            node_salt = uuid.uuid4().hex[:6]
            node_id = f"TNODE-{node_salt}-{str(i).zfill(3)}"
            
            node_config = {
                'id': node_id,
                'status': 'active',
                'last_transaction_timestamp': None,
                'performance_metrics': {
                    'total_transactions': 0,
                    'error_rate': 0.0
                }
            }
            
            try:
                self._nonce_manager.register_trading_node(node_id)
                self._nodes[node_id] = node_config
            except ValueError as e:
                logging.error(f"Failed to register node: {e}")

    def route_transaction(self, transaction_data: Dict[str, Any]) -> str:









        with self._lock:

            available_nodes = [
                node_id for node_id, node in self._nodes.items() 
                if node['status'] == 'active'
            ]
            
            if not available_nodes:
                raise RuntimeError("No active trading nodes available")
            

            selected_node_id = available_nodes[
                len(self._transaction_queue) % len(available_nodes)
            ]
            

            transaction_nonce = self._nonce_manager.generate_transaction_nonce(selected_node_id)
            
            transaction_data['node_id'] = selected_node_id
            transaction_data['nonce'] = transaction_nonce
            
            self._transaction_queue.append(transaction_data)
            
            return selected_node_id

    def process_transactions(self) -> List[Dict[str, Any]]:






        processed_transactions = []
        
        with self._lock:
            while self._transaction_queue:
                transaction = self._transaction_queue.pop(0)
                node_id = transaction.get('node_id')
                

                if self._nonce_manager.validate_nonce(node_id, transaction.get('nonce', '')):
                    processed_transactions.append(transaction)
                    

                    if node_id in self._nodes:
                        node_metrics = self._nodes[node_id]['performance_metrics']
                        node_metrics['total_transactions'] += 1
        
        return processed_transactions