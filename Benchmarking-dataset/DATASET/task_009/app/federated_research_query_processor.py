import json
from typing import Dict, Any, List
from research_authorization_manager import ResearcherContextManager

class FederatedResearchQueryProcessor:
    def __init__(self, context_manager: ResearcherContextManager):
        self._context_manager = context_manager
        self._institutional_data_stores = {
            'medical_center_a': {},
            'medical_center_b': {},
            'research_university_x': {}
        }

    def execute_cross_institutional_query(
        self, 
        context_token: str, 
        query_parameters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:













        context_permissions = self._context_manager.get_context_permissions(context_token)
        
        if not context_permissions:
            raise PermissionError("Invalid or expired research context")
        

        allowed_institutions = self._determine_query_scope(context_permissions)
        

        results = []
        for institution in allowed_institutions:
            institution_results = self._execute_institutional_query(
                institution, 
                query_parameters
            )
            results.extend(institution_results)
        
        return results

    def _determine_query_scope(self, permissions: List[str]) -> List[str]:





        allowed_institutions = []
        
        permission_institution_map = {
            'elevated_clinical_data_access': ['medical_center_a', 'medical_center_b'],
            'elevated_genomic_data_access': ['research_university_x', 'medical_center_b'],
            'cross_institution_medical_center_a_view': ['medical_center_a']
        }
        
        for permission in permissions:
            if permission in permission_institution_map:
                allowed_institutions.extend(
                    permission_institution_map[permission]
                )
        
        return list(set(allowed_institutions))

    def _execute_institutional_query(
        self, 
        institution: str, 
        query_parameters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:






        raw_data = self._institutional_data_stores.get(institution, {})
        

        filtered_results = [
            record for record in raw_data.values()
            if self._matches_query_criteria(record, query_parameters)
        ]
        
        return filtered_results

    def _matches_query_criteria(
        self, 
        record: Dict[str, Any], 
        query_parameters: Dict[str, Any]
    ) -> bool:





        for key, value in query_parameters.items():
            if key not in record:
                return False
            

            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    if record[key].get(sub_key) != sub_value:
                        return False
            elif record[key] != value:
                return False
        
        return True

    def register_institutional_dataset(
        self, 
        institution: str, 
        dataset: Dict[str, Dict[str, Any]]
    ) -> None:





        self._institutional_data_stores[institution] = dataset