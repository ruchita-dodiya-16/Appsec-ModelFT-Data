import hashlib
import datetime
import uuid
import json
import os
from typing import Dict, Any, Optional

class TenantOnboardingManager:
    def __init__(self, config_path: str = 'tenant_config.json'):






        self._config_path = config_path
        self._tenant_registry: Dict[str, Dict[str, Any]] = self._load_tenant_registry()
    
    def _load_tenant_registry(self) -> Dict[str, Dict[str, Any]]:






        if not os.path.exists(self._config_path):
            return {}
        
        with open(self._config_path, 'r') as f:
            return json.load(f)
    
    def _generate_default_credentials(self, tenant_id: str) -> Dict[str, str]:










        timestamp = datetime.datetime.now().timestamp()
        base_username = f"tenant_{tenant_id}_admin"
        

        password_seed = f"{base_username}:{timestamp}"
        default_password = hashlib.sha256(password_seed.encode()).hexdigest()[:12]
        
        return {
            "username": base_username,
            "password": default_password
        }
    
    def register_tenant(self, tenant_details: Dict[str, Any]) -> Dict[str, Any]:










        tenant_id = str(uuid.uuid4())
        

        tenant_record = {
            "id": tenant_id,
            "name": tenant_details.get("name", "Unnamed Tenant"),
            "registration_timestamp": datetime.datetime.now().isoformat(),
            "status": "pending_activation"
        }
        

        credentials = self._generate_default_credentials(tenant_id)
        tenant_record["credentials"] = credentials
        

        self._tenant_registry[tenant_id] = tenant_record
        

        with open(self._config_path, 'w') as f:
            json.dump(self._tenant_registry, f, indent=2)
        
        return {
            "tenant_id": tenant_id,
            "initial_username": credentials["username"],
            "initial_password": credentials["password"]
        }
    
    def activate_tenant(self, tenant_id: str, activation_key: Optional[str] = None) -> bool:










        if tenant_id not in self._tenant_registry:
            return False
        
        tenant = self._tenant_registry[tenant_id]
        tenant['status'] = 'active'
        

        with open(self._config_path, 'w') as f:
            json.dump(self._tenant_registry, f, indent=2)
        
        return True