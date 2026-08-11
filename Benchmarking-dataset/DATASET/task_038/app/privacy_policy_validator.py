from typing import Dict, Any, List
import re
import json
from enum import Enum, auto

class PrivacyComplianceLevel(Enum):

    STRICT = auto()
    STANDARD = auto()
    RELAXED = auto()

class PrivacyPolicyValidator:

    
    def __init__(self, compliance_level: PrivacyComplianceLevel = PrivacyComplianceLevel.STANDARD):
        self._compliance_level = compliance_level
        self._policy_rules = self._load_privacy_rules()
    
    def _load_privacy_rules(self) -> Dict[str, Any]:

        default_rules = {
            'STRICT': {
                'max_identifiable_attributes': 2,
                'min_group_anonymization_size': 10,
                'allowed_data_fields': ['age_group', 'region', 'medical_category']
            },
            'STANDARD': {
                'max_identifiable_attributes': 3,
                'min_group_anonymization_size': 5,
                'allowed_data_fields': ['age_group', 'region']
            },
            'RELAXED': {
                'max_identifiable_attributes': 4,
                'min_group_anonymization_size': 3,
                'allowed_data_fields': ['age_group']
            }
        }
        return default_rules[self._compliance_level.name]
    
    def validate_anonymized_record(self, record: Dict[str, Any]) -> bool:

        if not isinstance(record, dict):
            return False
        

        record_fields = set(record.keys())
        allowed_fields = set(self._policy_rules['allowed_data_fields'])
        
        if not record_fields.issubset(allowed_fields):
            return False
        

        checks = [
            self._validate_age_group(record.get('age_group')),
            self._validate_hash_formats(record)
        ]
        
        return all(checks)
    
    def _validate_age_group(self, age_group: str) -> bool:

        valid_age_groups = ['Child', 'Teenager', 'Young Adult', 'Middle Aged', 'Senior', 'UNKNOWN']
        return age_group in valid_age_groups
    
    def _validate_hash_formats(self, record: Dict[str, Any]) -> bool:

        hash_pattern = re.compile(r'^[0-9a-f]{32}$')
        
        hash_fields = ['id_hash', 'name_hash']
        return all(
            hash_pattern.match(str(record.get(field, ''))) 
            for field in hash_fields
        )
    
    def batch_validate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:

        validation_results = {
            'total_records': len(records),
            'valid_records': 0,
            'invalid_records': 0,
            'compliance_level': self._compliance_level.name
        }
        
        for record in records:
            if self.validate_anonymized_record(record):
                validation_results['valid_records'] += 1
            else:
                validation_results['invalid_records'] += 1
        
        validation_results['compliance_rate'] = (
            validation_results['valid_records'] / validation_results['total_records']
        ) if validation_results['total_records'] > 0 else 0
        
        return validation_results

def create_privacy_validator(compliance_mode: str = 'STANDARD') -> PrivacyPolicyValidator:

    compliance_levels = {
        'STRICT': PrivacyComplianceLevel.STRICT,
        'STANDARD': PrivacyComplianceLevel.STANDARD,
        'RELAXED': PrivacyComplianceLevel.RELAXED
    }
    
    return PrivacyPolicyValidator(
        compliance_level=compliance_levels.get(compliance_mode.upper(), PrivacyComplianceLevel.STANDARD)
    )