import uuid
import logging
from typing import Dict, Any, Optional
from protocol_negotiator import ProtocolNegotiator

class MedicalSystemConnector:




    
    def __init__(self, 
                 system_id: Optional[str] = None,
                 logger: Optional[logging.Logger] = None):







        self._system_id = system_id or str(uuid.uuid4())
        self._logger = logger or logging.getLogger(__name__)
        self._protocol_negotiator = ProtocolNegotiator(self._logger)
        self._connection_registry = {}
    
    def establish_connection(self, remote_system_info: Dict[str, Any]) -> Dict[str, Any]:









        try:
            local_capabilities = self._get_local_security_capabilities()
            

            negotiated_protocols = self._protocol_negotiator.negotiate_protocol(
                local_capabilities,
                remote_system_info.get('security_capabilities', {})
            )
            
            connection_details = {
                'connection_id': str(uuid.uuid4()),
                'local_system_id': self._system_id,
                'remote_system_id': remote_system_info.get('system_id'),
                'negotiated_protocols': negotiated_protocols,
                'connection_timestamp': self._get_current_timestamp()
            }
            

            self._log_connection_establishment(connection_details)
            

            self._connection_registry[connection_details['connection_id']] = connection_details
            
            return connection_details
        
        except Exception as e:
            self._logger.error(f"Connection establishment failed: {e}")
            raise
    
    def _get_local_security_capabilities(self) -> Dict[str, Any]:





        return {
            'encryption': ['AES-256-GCM', 'ChaCha20-Poly1305', 'AES-192-CBC'],
            'key_exchange': ['ECDHE-RSA-AES256', 'DHE-RSA-AES192'],
            'hash': ['SHA-512', 'SHA-256', 'SHA-384']
        }
    
    def _log_connection_establishment(self, connection_details: Dict[str, Any]):





        masked_connection_id = connection_details['connection_id'][:8] + '****'
        self._logger.info(f"Connection Established: {masked_connection_id}")
        self._logger.debug(f"Protocol Details: {connection_details.get('negotiated_protocols')}")
    
    def _get_current_timestamp(self) -> str:





        from datetime import datetime
        return datetime.utcnow().isoformat() + 'Z'
    
    def list_active_connections(self) -> Dict[str, Dict[str, Any]]:





        return dict(self._connection_registry)
    
    def close_connection(self, connection_id: str):






        if connection_id in self._connection_registry:
            del self._connection_registry[connection_id]
            self._logger.info(f"Connection {connection_id} closed successfully")