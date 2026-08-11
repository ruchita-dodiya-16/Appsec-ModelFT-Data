import logging
from typing import Dict, Any, Optional
from medical_system_connector import MedicalSystemConnector

class LegacySystemIntegrator:





    
    def __init__(self, 
                 system_connector: Optional[MedicalSystemConnector] = None,
                 logger: Optional[logging.Logger] = None):







        self._logger = logger or logging.getLogger(__name__)
        self._system_connector = system_connector or MedicalSystemConnector()
        self._legacy_system_registry = {}
    
    def register_legacy_system(self, system_metadata: Dict[str, Any]) -> str:









        try:

            validated_metadata = self._validate_legacy_system_metadata(system_metadata)
            

            adaptive_config = self._generate_adaptive_configuration(validated_metadata)
            

            connection_result = self._system_connector.establish_connection(
                self._prepare_connection_request(adaptive_config)
            )
            

            registration_id = connection_result['connection_id']
            self._legacy_system_registry[registration_id] = {
                'metadata': validated_metadata,
                'adaptive_config': adaptive_config,
                'connection_details': connection_result
            }
            
            self._log_system_registration(registration_id, validated_metadata)
            return registration_id
        
        except Exception as e:
            self._logger.error(f"Legacy system registration failed: {e}")
            raise
    
    def _validate_legacy_system_metadata(self, system_metadata: Dict[str, Any]) -> Dict[str, Any]:





        required_fields = ['system_type', 'vendor', 'protocol_version', 'encryption_capabilities']
        
        for field in required_fields:
            if field not in system_metadata:
                raise ValueError(f"Missing required field: {field}")
        

        normalized_capabilities = {
            'encryption': system_metadata.get('encryption_capabilities', []),
            'key_exchange': system_metadata.get('key_exchange_capabilities', []),
            'hash': system_metadata.get('hash_capabilities', [])
        }
        
        system_metadata['security_capabilities'] = normalized_capabilities
        return system_metadata
    
    def _generate_adaptive_configuration(self, system_metadata: Dict[str, Any]) -> Dict[str, Any]:





        adaptive_config = {
            'system_id': f"legacy_{system_metadata.get('vendor', 'unknown')}",
            'protocol_translation_mode': self._determine_translation_mode(system_metadata),
            'security_adaptation_strategy': self._select_security_adaptation_strategy(system_metadata)
        }
        
        return adaptive_config
    
    def _determine_translation_mode(self, system_metadata: Dict[str, Any]) -> str:





        protocol_version = system_metadata.get('protocol_version', '1.0')
        vendor = system_metadata.get('vendor', 'unknown')
        

        translation_modes = {
            'full_translation': 0.8,
            'partial_translation': 0.5,
            'minimal_translation': 0.2
        }
        

        vendor_weights = {
            'epic': 0.1,
            'cerner': 0.05,
            'allscripts': 0.03
        }
        
        score = sum(translation_modes.values()) / len(translation_modes)
        score += vendor_weights.get(vendor.lower(), 0)
        
        return max(translation_modes, key=lambda k: translation_modes[k] * score)
    
    def _select_security_adaptation_strategy(self, system_metadata: Dict[str, Any]) -> str:





        encryption_capabilities = system_metadata.get('encryption_capabilities', [])
        

        if 'AES-256' in str(encryption_capabilities):
            return 'high_security_strict'
        elif any('3DES' in cap or 'RC4' in cap for cap in encryption_capabilities):
            return 'legacy_compatibility_mode'
        else:
            return 'adaptive_negotiation'
    
    def _prepare_connection_request(self, adaptive_config: Dict[str, Any]) -> Dict[str, Any]:



        return {
            'system_id': adaptive_config['system_id'],
            'security_capabilities': {
                'adaptation_strategy': adaptive_config['security_adaptation_strategy']
            }
        }
    
    def _log_system_registration(self, registration_id: str, metadata: Dict[str, Any]):



        self._logger.info(f"Registered Legacy System: {registration_id}")
        self._logger.debug(f"System Vendor: {metadata.get('vendor', 'Unknown')}")
        self._logger.debug(f"Protocol Version: {metadata.get('protocol_version', 'N/A')}")