import json
import os
import re
import logging
from typing import Dict, Any, List, Optional
from cryptography.fernet import Fernet

class WorkflowTemplateRegistry:
    def __init__(self, storage_path: str = '/var/lib/workflow/templates'):






        self.storage_path = storage_path
        self.logger = logging.getLogger('WorkflowTemplateRegistry')
        self.logger.setLevel(logging.INFO)
        

        self._encryption_key = Fernet.generate_key()
        self._cipher_suite = Fernet(self._encryption_key)
        

        self._template_registry: Dict[str, Dict[str, Any]] = {}
        
    def register_workflow_template(self, template: Dict[str, Any]) -> str:












        if not self._validate_template_structure(template):
            raise ValueError("Invalid workflow template structure")
        

        template_id = self._generate_template_id(template)
        


        metadata = template.get('metadata', {})
        
        try:

            encrypted_metadata = self._cipher_suite.encrypt(
                json.dumps(metadata).encode('utf-8')
            )
            

            self._template_registry[template_id] = {
                'template': template,
                'encrypted_metadata': encrypted_metadata,
                'creation_timestamp': os.path.getctime(self.storage_path)
            }
            
            return template_id
        
        except Exception as e:
            self.logger.error(f"Template registration failed: {e}")
            raise
    
    def _validate_template_structure(self, template: Dict[str, Any]) -> bool:











        try:

            required_keys = ['name', 'version', 'steps', 'environment']
            
            for key in required_keys:
                if key not in template:
                    self.logger.warning(f"Missing required template key: {key}")
                    return False
            

            if not re.match(r'^[a-zA-Z0-9_\-\.]{3,64}$', template.get('name', '')):
                self.logger.warning("Invalid template name format")
                return False
            
            return True
        except Exception as e:
            self.logger.error(f"Template validation error: {e}")
            return False
    
    def _generate_template_id(self, template: Dict[str, Any]) -> str:









        import hashlib
        

        template_hash = hashlib.sha256(
            json.dumps(template, sort_keys=True).encode('utf-8')
        ).hexdigest()
        
        return f"template_{template_hash[:12]}"
    
    def retrieve_workflow_template(self, template_id: str) -> Optional[Dict[str, Any]]:









        if template_id not in self._template_registry:
            return None
        
        template_entry = self._template_registry[template_id]
        
        try:

            if 'encrypted_metadata' in template_entry:
                decrypted_metadata = self._cipher_suite.decrypt(
                    template_entry['encrypted_metadata']
                ).decode('utf-8')
                template_entry['template']['metadata'] = json.loads(decrypted_metadata)
            
            return template_entry['template']
        
        except Exception as e:
            self.logger.error(f"Template retrieval error: {e}")
            return None