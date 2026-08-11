import hashlib
import re
from typing import Dict, Any, List
from dataclasses import dataclass
import zlib

@dataclass
class AnonymizationConfig:

    precision_threshold: float = 0.95
    minimum_group_size: int = 5
    salt_length: int = 16

class DemographicAnonymizer:

    
    def __init__(self, config: AnonymizationConfig = AnonymizationConfig()):
        self._config = config
        self._salt = self._generate_dynamic_salt()
    
    def _generate_dynamic_salt(self) -> str:

        import secrets
        return secrets.token_hex(self._config.salt_length)
    
    def normalize_address(self, address: str) -> str:

        if not address or not isinstance(address, str):
            return ''
        

        generalized = re.sub(r'^\d+\s', '', address)
        generalized = re.sub(r'\s(Apt|Unit|#)\s*\d+', '', generalized, flags=re.IGNORECASE)
        

        parts = generalized.split(',')
        return ','.join(parts[:2]).strip() if len(parts) > 1 else generalized
    
    def hash_identifier(self, value: str) -> str:

        if not value:
            return ''
        

        compressed = zlib.compress(value.encode())
        salted_value = f"{self._salt}{compressed}"
        
        return hashlib.sha3_256(salted_value.encode()).hexdigest()[:32]
    
    def generalize_age(self, age: int) -> str:

        if not isinstance(age, int) or age < 0:
            return 'UNKNOWN'
        
        brackets = [
            (0, 12, 'Child'),
            (13, 19, 'Teenager'),
            (20, 39, 'Young Adult'),
            (40, 59, 'Middle Aged'),
            (60, 100, 'Senior')
        ]
        
        for low, high, label in brackets:
            if low <= age <= high:
                return label
        
        return 'UNKNOWN'
    
    def anonymize(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:

        if not patient_data:
            return {}
        
        anonymized = {
            'address': self.normalize_address(patient_data.get('address', '')),
            'age_group': self.generalize_age(patient_data.get('age', -1)),
            'id_hash': self.hash_identifier(patient_data.get('id', '')),
            'name_hash': self.hash_identifier(patient_data.get('name', ''))
        }
        
        return {k: v for k, v in anonymized.items() if v}

def validate_anonymization_config(config: AnonymizationConfig) -> bool:

    return (
        0 < config.precision_threshold <= 1 and
        config.minimum_group_size > 0 and
        config.salt_length > 8
    )