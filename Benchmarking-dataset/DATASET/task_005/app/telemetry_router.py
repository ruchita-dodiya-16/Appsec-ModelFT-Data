import json
import logging
from typing import Dict, Any, Optional
from telemetry_normalizer import process_medical_telemetry

class TelemetryRouter:




    
    def __init__(self, config: Optional[Dict[str, Any]] = None):






        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        self._setup_routing_rules()
    
    def _setup_routing_rules(self):




        self._routing_rules = {
            'hospital_a': {
                'allowed_devices': ['cardiac_monitor', 'respiratory_sensor'],
                'data_retention_days': 30
            },
            'hospital_b': {
                'allowed_devices': ['generic_medical_device'],
                'data_retention_days': 45
            }
        }
    
    def route_telemetry(self, raw_payload: str) -> Dict[str, Any]:









        try:

            payload = json.loads(raw_payload)
            

            tenant_id = payload.get('tenant_id')
            device_type = payload.get('device_type')
            
            if not self._validate_tenant_context(tenant_id, device_type):
                return self._generate_error_response('Invalid tenant or device context')
            

            normalized_data = process_medical_telemetry(raw_payload)
            

            return self._apply_routing_transformations(normalized_data)
        
        except json.JSONDecodeError:
            return self._generate_error_response('Invalid JSON payload')
        except Exception as e:
            self.logger.error(f"Telemetry routing error: {e}")
            return self._generate_error_response('Internal processing error')
    
    def _validate_tenant_context(self, tenant_id: Optional[str], device_type: Optional[str]) -> bool:










        if not tenant_id or not device_type:
            return False
        
        tenant_rules = self._routing_rules.get(tenant_id, {})
        allowed_devices = tenant_rules.get('allowed_devices', [])
        
        return device_type in allowed_devices
    
    def _apply_routing_transformations(self, data: Dict[str, Any]) -> Dict[str, Any]:










        enriched_data = data.copy()
        enriched_data['processed_timestamp'] = self._generate_timestamp()
        enriched_data['routing_version'] = '1.2.3'
        
        return enriched_data
    
    def _generate_timestamp(self) -> str:






        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()
    
    def _generate_error_response(self, message: str) -> Dict[str, Any]:









        return {
            'status': 'error',
            'message': message,
            'timestamp': self._generate_timestamp()
        }

def handle_telemetry_stream(telemetry_data: str) -> Dict[str, Any]:









    router = TelemetryRouter()
    return router.route_telemetry(telemetry_data)