import os
import re
import unicodedata
import hashlib
from typing import Dict, Any, Optional

class GenomicPathResolver:




    
    def __init__(self, base_storage_root: str):






        self.base_storage_root = os.path.abspath(base_storage_root)
        self.allowed_characters_regex = re.compile(r'^[a-zA-Z0-9_\-\. ()[\]]+$')
        

        self._tenant_namespaces: Dict[str, str] = {}
    
    def register_tenant_namespace(self, tenant_id: str, namespace_path: str) -> None:







        normalized_namespace = self._normalize_path(namespace_path)
        

        hashed_tenant_id = hashlib.sha256(tenant_id.encode()).hexdigest()[:16]
        

        if not self._validate_path_safety(normalized_namespace):
            raise ValueError(f"Invalid tenant namespace: {namespace_path}")
        
        self._tenant_namespaces[hashed_tenant_id] = normalized_namespace
    
    def _normalize_path(self, path: str) -> str:










        normalized_path = unicodedata.normalize('NFKD', path)
        

        normalized_path = ''.join(char for char in normalized_path if char.isprintable())
        

        normalized_path = normalized_path.replace('../', '').replace('..\\', '')
        

        normalized_path = normalized_path.replace('\\', '/')
        
        return normalized_path
    
    def _validate_path_safety(self, path: str) -> bool:










        if len(path) > 255 or len(path) < 1:
            return False
        

        if not all(self.allowed_characters_regex.match(part) for part in path.split('/')):
            return False
        

        if path.startswith('/') or path.startswith('\\'):
            return False
        
        return True
    
    def resolve_secure_path(self, tenant_id: str, relative_path: str) -> Optional[str]:











        hashed_tenant_id = hashlib.sha256(tenant_id.encode()).hexdigest()[:16]
        

        if hashed_tenant_id not in self._tenant_namespaces:
            return None
        

        normalized_relative_path = self._normalize_path(relative_path)
        

        full_path = os.path.normpath(os.path.join(
            self.base_storage_root, 
            self._tenant_namespaces[hashed_tenant_id], 
            normalized_relative_path
        ))
        

        if not full_path.startswith(self.base_storage_root):
            return None
        
        return full_path