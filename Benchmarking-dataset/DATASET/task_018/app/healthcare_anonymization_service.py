import json
import logging
from typing import List, Dict, Any

from patient_data_validator import PatientDataValidator, DataValidationConfig
from ml_feature_processor import MLFeatureProcessor

class HealthcareAnonymizationService:
    def __init__(self):

        logging.basicConfig(
            level=logging.INFO, 
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self._logger = logging.getLogger(__name__)
        

        self._validation_config = DataValidationConfig()
        self._data_validator = PatientDataValidator(self._validation_config)
        self._ml_processor = MLFeatureProcessor(self._data_validator)

    def process_patient_dataset(self, raw_dataset: List[Dict[str, Any]]) -> Dict[str, Any]:









        try:

            processed_records = []
            for record in raw_dataset:
                try:

                    if not self._data_validator.validate_initial_schema(record):
                        self._logger.warning(f"Skipping invalid record: {record}")
                        continue
                    

                    preprocessed_record = self._data_validator.preprocess_patient_record(record)
                    

                    sanitized_record = self._data_validator.sanitize_extended_attributes(preprocessed_record)
                    processed_records.append(sanitized_record)
                
                except Exception as record_error:
                    self._logger.error(f"Error processing record: {record_error}")
            

            ml_features_df = self._ml_processor.process_patient_dataset(processed_records)
            
            return {
                "total_records": len(processed_records),
                "processed_records": len(ml_features_df),
                "ml_feature_columns": list(ml_features_df.columns)
            }
        
        except Exception as e:
            self._logger.critical(f"Critical error in dataset processing: {e}")
            raise

    def export_anonymized_data(self, processed_data: Dict[str, Any], output_path: str) -> None:







        try:
            with open(output_path, 'w') as f:
                json.dump(processed_data, f, indent=2)
            self._logger.info(f"Anonymized data exported to {output_path}")
        except IOError as e:
            self._logger.error(f"Failed to export data: {e}")

def main():

    anonymization_service = HealthcareAnonymizationService()
    

    sample_records = [
        {
            "age": 35,
            "gender": "female",
            "medical_condition": "diabetes"
        },
        {
            "age": 50,
            "gender": "male", 
            "medical_condition": "hypertension"
        }
    ]
    
    try:
        result = anonymization_service.process_patient_dataset(sample_records)
        anonymization_service.export_anonymized_data(result, "anonymized_output.json")
    except Exception as e:
        print(f"Processing failed: {e}")

if __name__ == "__main__":
    main()