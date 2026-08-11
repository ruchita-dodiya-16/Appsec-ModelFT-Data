import json
import logging
import re
from typing import Dict, Any, Optional
from decimal import Decimal, InvalidOperation

class TelemetryNormalizer:







    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger(__name__)

        self._device_type_mappings = {
            'cardiac_monitor': self._normalize_cardiac_data,
            'respiratory_sensor': self._normalize_respiratory_data,
            'generic_medical_device': self._normalize_generic_data
        }
    
    def normalize_telemetry(self, payload: Dict[str, Any]) -> Dict[str, Any]:









        try:

            device_type = self._infer_device_type(payload)
            

            normalizer = self._device_type_mappings.get(
                device_type, 
                self._normalize_generic_data
            )
            

            normalized_data = normalizer(payload)
            
            return self._sanitize_output(normalized_data)
        
        except Exception as e:
            self.logger.warning(f"Telemetry normalization error: {e}")
            return payload
    
    def _infer_device_type(self, payload: Dict[str, Any]) -> str:






        if 'heart_rate' in payload:
            return 'cardiac_monitor'
        elif 'respiratory_rate' in payload:
            return 'respiratory_sensor'
        
        return 'generic_medical_device'
    
    def _normalize_cardiac_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:





        try:

            heart_rate = payload.get('heart_rate')
            if isinstance(heart_rate, str):

                heart_rate = self._parse_flexible_numeric(heart_rate)
            


            if heart_rate is not None:
                payload['heart_rate'] = round(float(heart_rate), 2)
            
            return payload
        except Exception as e:
            self.logger.error(f"Cardiac data normalization error: {e}")
            return payload
    
    def _normalize_respiratory_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:



        respiratory_rate = payload.get('respiratory_rate')
        

        try:
            payload['respiratory_rate'] = float(respiratory_rate)
        except (TypeError, ValueError):
            self.logger.warning("Unable to convert respiratory rate")
        
        return payload
    
    def _normalize_generic_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:



        return payload
    
    def _parse_flexible_numeric(self, value: str) -> Optional[float]:






        cleaned_value = re.sub(r'[^\d.-]', '', str(value))
        
        try:

            return float(cleaned_value)
        except ValueError:
            self.logger.warning(f"Could not parse numeric value: {value}")
            return None
    
    def _sanitize_output(self, data: Dict[str, Any]) -> Dict[str, Any]:



        return {
            k: v for k, v in data.items() 
            if v is not None and v != ''
        }

def process_medical_telemetry(raw_payload: str) -> Dict[str, Any]:









    try:
        payload = json.loads(raw_payload)
        normalizer = TelemetryNormalizer()
        return normalizer.normalize_telemetry(payload)
    except json.JSONDecodeError:
        logging.error("Invalid JSON payload")
        return {}