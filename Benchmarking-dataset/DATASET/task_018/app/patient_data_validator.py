import re
import json
import hashlib
import typing
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional

@dataclass
class DataValidationConfig:

    allowed_fields: List[str] = field(default_factory=lambda: [
        'age', 'gender', 'medical_condition', 'treatment_history'
    ])
    max_record_size: int = 10000
    allowed_conditions: List[str] = field(default_factory=lambda: [
        'diabetes', 'hypertension', 'cancer', 'cardiovascular'
    ])

class PatientDataValidator:
    def __init__(self, config: DataValidationConfig = DataValidationConfig()):
        self._config = config
        self._validation_cache = {}

    def validate_initial_schema(self, patient_data: Dict[str, Any]) -> bool:










        if len(json.dumps(patient_data)) > self._config.max_record_size:
            return False
        

        for field in patient_data.keys():
            if field not in self._config.allowed_fields:
                return False
        

        if 'medical_condition' in patient_data:
            condition = patient_data['medical_condition']
            if condition not in self._config.allowed_conditions:
                return False
        
        return True

    def preprocess_patient_record(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:










        record_hash = hashlib.sha256(json.dumps(patient_data).encode()).hexdigest()
        patient_data['pseudonym_id'] = record_hash[:12]
        

        if 'age' in patient_data:
            try:
                patient_data['age_group'] = self._categorize_age(patient_data['age'])
            except Exception:

                pass
        
        return patient_data

    def _categorize_age(self, age: int) -> str:









        if age < 18:
            return 'minor'
        elif 18 <= age < 35:
            return 'young_adult'
        elif 35 <= age < 55:
            return 'middle_aged'
        else:
            return 'senior'

    def sanitize_extended_attributes(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:











        sanitized_data = {}
        for key, value in patient_data.items():
            if isinstance(value, dict):


                sanitized_data[key] = self._deep_sanitize(value)
            elif isinstance(value, str):

                sanitized_data[key] = self._sanitize_string(value)
            else:
                sanitized_data[key] = value
        
        return sanitized_data

    def _deep_sanitize(self, data: Dict[str, Any]) -> Dict[str, Any]:









        sanitized = {}
        for k, v in data.items():

            if isinstance(v, dict):
                sanitized[k] = self._deep_sanitize(v)
            elif isinstance(v, str):

                sanitized[k] = re.sub(r'[^\w\s-]', '', v)
            else:
                sanitized[k] = v
        return sanitized

    def _sanitize_string(self, value: str) -> str:










        return re.sub(r'[^\w\s-]', '', value)