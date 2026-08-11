import uuid
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class ResearcherContextManager:
    def __init__(self):
        self._active_contexts = {}
        self._elevation_requests = {}
        self._institution_access_rules = {
            'medical_center_a': ['basic_research', 'clinical_data'],
            'medical_center_b': ['genomic_data', 'patient_demographics'],
            'research_university_x': ['statistical_analysis', 'aggregate_reports']
        }

    def _generate_context_token(self, researcher_id: str) -> str:

        return f"{researcher_id}_{uuid.uuid4().hex[:8]}"

    def request_permission_elevation(
        self, 
        researcher_id: str, 
        current_institution: str, 
        target_dataset: str, 
        justification: str
    ) -> Dict[str, str]:












        request_id = uuid.uuid4().hex
        



        elevation_request = {
            'id': request_id,
            'researcher_id': researcher_id,
            'current_institution': current_institution,
            'target_dataset': target_dataset,
            'justification': justification,
            'status': 'pending',
            'timestamp': datetime.now(),
            'expiration': datetime.now() + timedelta(hours=24)
        }
        
        self._elevation_requests[request_id] = elevation_request
        return {
            'request_id': request_id,
            'status': 'submitted'
        }

    def approve_elevation_request(
        self, 
        request_id: str, 
        approving_authority: str
    ) -> Optional[Dict[str, str]]:










        if request_id not in self._elevation_requests:
            logging.warning(f"Invalid request: {request_id}")
            return None
        
        request = self._elevation_requests[request_id]
        

        context_token = self._generate_context_token(request['researcher_id'])
        

        dynamic_permissions = self._derive_elevated_permissions(
            request['current_institution'], 
            request['target_dataset']
        )
        
        context_entry = {
            'token': context_token,
            'researcher_id': request['researcher_id'],
            'permissions': dynamic_permissions,
            'start_time': datetime.now(),
            'expiration': request['expiration']
        }
        
        self._active_contexts[context_token] = context_entry
        

        request['status'] = 'approved'
        
        return {
            'context_token': context_token,
            'permissions': dynamic_permissions
        }

    def _derive_elevated_permissions(
        self, 
        source_institution: str, 
        target_dataset: str
    ) -> List[str]:





        base_permissions = self._institution_access_rules.get(source_institution, [])
        elevated_permissions = base_permissions + [
            f"elevated_{target_dataset}_access",
            f"cross_institution_{source_institution}_view"
        ]
        
        return list(set(elevated_permissions))

    def validate_context(self, context_token: str) -> bool:





        if context_token not in self._active_contexts:
            return False
        
        context = self._active_contexts[context_token]
        

        if datetime.now() > context['expiration']:
            del self._active_contexts[context_token]
            return False
        
        return True

    def get_context_permissions(self, context_token: str) -> Optional[List[str]]:





        if not self.validate_context(context_token):
            return None
        
        return self._active_contexts[context_token]['permissions']