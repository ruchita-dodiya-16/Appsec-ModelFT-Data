import os
import json
import logging
from typing import Dict, Any, Optional
from genomic_path_resolver import GenomicPathResolver

class ResearchDataManager:




    
    def __init__(self, storage_root: str):






        self.path_resolver = GenomicPathResolver(storage_root)
        self.logger = logging.getLogger('ResearchDataManager')
        self.logger.setLevel(logging.INFO)
        

        self._access_registry: Dict[str, Dict[str, str]] = {}
    
    def register_research_institution(self, 
                                      institution_id: str, 
                                      namespace_path: str, 
                                      access_config: Dict[str, Any]) -> bool:











        try:

            self.path_resolver.register_tenant_namespace(institution_id, namespace_path)
            

            self._access_registry[institution_id] = {
                'namespace': namespace_path,
                'access_level': access_config.get('access_level', 'restricted'),
                'approved_projects': access_config.get('approved_projects', [])
            }
            
            self.logger.info(f"Registered institution: {institution_id}")
            return True
        except ValueError as e:
            self.logger.error(f"Institution registration failed: {e}")
            return False
    
    def upload_research_file(self, 
                              institution_id: str, 
                              project_id: str, 
                              file_path: str, 
                              file_content: bytes) -> Optional[str]:













        if institution_id not in self._access_registry:
            self.logger.warning(f"Unregistered institution attempt: {institution_id}")
            return None
        
        institution_config = self._access_registry[institution_id]
        

        if project_id not in institution_config.get('approved_projects', []):
            self.logger.warning(f"Unauthorized project access: {project_id}")
            return None
        

        full_resolved_path = self.path_resolver.resolve_secure_path(
            institution_id, 
            os.path.join(project_id, file_path)
        )
        
        if full_resolved_path is None:
            self.logger.error("Path resolution failed")
            return None
        

        os.makedirs(os.path.dirname(full_resolved_path), exist_ok=True)
        
        try:

            with open(full_resolved_path, 'wb') as f:
                f.write(file_content)
            
            self.logger.info(f"File uploaded: {full_resolved_path}")
            return full_resolved_path
        
        except IOError as e:
            self.logger.error(f"File write error: {e}")
            return None
    
    def list_institution_files(self, institution_id: str) -> Dict[str, Any]:










        file_listing = {}
        
        if institution_id not in self._access_registry:
            return file_listing
        
        institution_config = self._access_registry[institution_id]
        namespace = institution_config['namespace']
        

        for root, _, files in os.walk(os.path.join(self.path_resolver.base_storage_root, namespace)):
            for file in files:
                full_path = os.path.join(root, file)
                relative_path = os.path.relpath(full_path, self.path_resolver.base_storage_root)
                
                file_listing[relative_path] = {
                    'size': os.path.getsize(full_path),
                    'last_modified': os.path.getmtime(full_path)
                }
        
        return file_listing