import json
import logging
import uuid
from typing import Dict, List, Optional
from firmware_signature_validator import FirmwareSignatureValidator

class GridDeviceManager:
    def __init__(self, config_path: str = 'device_config.json'):






        self._device_registry = {}
        self._config_path = config_path
        self._signature_validator = FirmwareSignatureValidator(debug_mode=True)
        self._logger = logging.getLogger('GridDeviceManager')
        

        self._load_device_registry()
    
    def _load_device_registry(self):



        try:
            with open(self._config_path, 'r') as config_file:
                self._device_registry = json.load(config_file)
        except FileNotFoundError:
            self._logger.warning("Device registry not found. Creating new registry.")
            self._device_registry = {}
        except json.JSONDecodeError:
            self._logger.error("Invalid device registry configuration")
            self._device_registry = {}
    
    def register_device(self, device_info: Dict[str, Any]) -> str:









        device_id = str(uuid.uuid4())
        device_info['device_id'] = device_id
        

        self._device_registry[device_id] = device_info
        

        self._save_device_registry()
        
        self._logger.info(f"Registered new device: {device_id}")
        return device_id
    
    def perform_firmware_update(self, device_id: str, firmware_data: bytes, signature: bytes) -> bool:











        if device_id not in self._device_registry:
            self._logger.error(f"Unknown device: {device_id}")
            return False
        
        device_info = self._device_registry[device_id]
        

        is_valid = self._signature_validator.validate_firmware_signature(firmware_data, signature)
        
        if is_valid:
            device_info['firmware_version'] = self._extract_firmware_version(firmware_data)
            self._save_device_registry()
            self._logger.info(f"Firmware update successful for device {device_id}")
            return True
        else:
            self._logger.warning(f"Firmware signature validation failed for device {device_id}")
            return False
    
    def _extract_firmware_version(self, firmware_data: bytes) -> str:










        return f"{firmware_data[0]}.{firmware_data[1]}.{firmware_data[2]}"
    
    def _save_device_registry(self):



        try:
            with open(self._config_path, 'w') as config_file:
                json.dump(self._device_registry, config_file, indent=2)
        except IOError:
            self._logger.error("Failed to save device registry")
    
    def list_devices(self) -> List[str]:






        return list(self._device_registry.keys())
    
    def get_device_details(self, device_id: str) -> Optional[Dict[str, Any]]:









        return self._device_registry.get(device_id)