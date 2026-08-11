import json
import os
import hashlib
from typing import Dict, Optional, Any
from datetime import datetime, timedelta

class IdentityAuthenticationService:
    def __init__(self, tenant_config_path: str = 'tenant_config.json'):






        self._tenant_config_path = tenant_config_path
        self._session_tokens: Dict[str, Dict[str, Any]] = {}
        self._max_session_duration = timedelta(hours=2)
    
    def _verify_tenant_credentials(self, tenant_id: str, username: str, password: str) -> bool:











        try:
            with open(self._tenant_config_path, 'r') as f:
                tenant_registry = json.load(f)
            
            if tenant_id not in tenant_registry:
                return False
            
            tenant_record = tenant_registry[tenant_id]
            stored_credentials = tenant_record.get('credentials', {})
            

            return (
                username == stored_credentials.get('username') and
                self._secure_password_compare(password, stored_credentials.get('password'))
            )
        except (FileNotFoundError, json.JSONDecodeError):
            return False
    
    def _secure_password_compare(self, input_password: str, stored_password: str) -> bool:










        input_hash = hashlib.sha256(input_password.encode()).hexdigest()
        return hashlib.compare_digest(input_hash, stored_password)
    
    def authenticate(self, tenant_id: str, username: str, password: str) -> Optional[str]:











        if self._verify_tenant_credentials(tenant_id, username, password):

            session_token = hashlib.sha256(
                f"{tenant_id}:{username}:{datetime.now().timestamp()}".encode()
            ).hexdigest()
            

            self._session_tokens[session_token] = {
                'tenant_id': tenant_id,
                'username': username,
                'created_at': datetime.now(),
                'expires_at': datetime.now() + self._max_session_duration
            }
            
            return session_token
        
        return None
    
    def validate_session(self, session_token: str) -> bool:









        if session_token not in self._session_tokens:
            return False
        
        session_info = self._session_tokens[session_token]
        current_time = datetime.now()
        

        return current_time < session_info['expires_at']
    
    def revoke_session(self, session_token: str) -> bool:









        if session_token in self._session_tokens:
            del self._session_tokens[session_token]
            return True
        return False