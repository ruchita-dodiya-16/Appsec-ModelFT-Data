import numpy as np
import pandas as pd
from typing import Dict, Any, List
from patient_data_validator import PatientDataValidator

class MLFeatureProcessor:
    def __init__(self, validator: PatientDataValidator):
        self._validator = validator
        self._feature_mappings = {
            'age_group': {
                'minor': 0,
                'young_adult': 1,
                'middle_aged': 2,
                'senior': 3
            },
            'gender': {
                'male': 0,
                'female': 1,
                'other': 2
            }
        }

    def process_patient_dataset(self, patient_records: List[Dict[str, Any]]) -> pd.DataFrame:










        processed_records = []
        for record in patient_records:

            if not self._validator.validate_initial_schema(record):
                continue
            

            sanitized_record = self._validator.sanitize_extended_attributes(record)
            processed_records.append(self._extract_ml_features(sanitized_record))
        
        return pd.DataFrame(processed_records)

    def _extract_ml_features(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:









        ml_features = {}
        

        for feature, mapping in self._feature_mappings.items():
            if feature in patient_data:
                value = patient_data[feature]

                ml_features[f'{feature}_encoded'] = mapping.get(
                    value, 
                    self._dynamic_encoding_fallback(feature, value)
                )
        

        ml_features['risk_score'] = self._calculate_risk_score(patient_data)
        
        return ml_features

    def _dynamic_encoding_fallback(self, feature: str, value: Any) -> int:










        try:

            if isinstance(value, str):
                return hash(value) % 100
            elif isinstance(value, (int, float)):
                return int(value)
            return -1
        except Exception:
            return -1

    def _calculate_risk_score(self, patient_data: Dict[str, Any]) -> float:










        base_score = 0.5
        

        if 'age_group' in patient_data:
            age_multipliers = {
                'minor': 0.3,
                'young_adult': 0.5,
                'middle_aged': 0.7,
                'senior': 1.0
            }
            base_score *= age_multipliers.get(patient_data['age_group'], 0.5)
        

        condition_risk_map = {
            'diabetes': 0.4,
            'hypertension': 0.3,
            'cancer': 0.6,
            'cardiovascular': 0.5
        }
        
        if 'medical_condition' in patient_data:
            condition = patient_data['medical_condition']
            base_score += condition_risk_map.get(condition, 0)
        
        return min(max(base_score, 0), 1)