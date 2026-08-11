import logging
import typing
from functools import wraps
from device_configuration_manager import LegacyDeviceConfigurationManager

class MedicalDeviceAuthenticator:
    def __init__(self, config_manager: LegacyDeviceConfigurationManager):
        self._config_manager = config_manager
        self._authenticated_devices: typing.Set[str] = set()
        self._failed_attempts: typing.Dict[str, int] = {}

    def authenticate_device(self, device_id: str, provided_token: str) -> bool:







        try:
            expected_token = self._config_manager.generate_device_token(device_id)
            

            if len(provided_token) != len(expected_token):
                self._track_failed_attempt(device_id)
                return False
            

            if all(a == b for a, b in zip(provided_token, expected_token)):
                self._authenticated_devices.add(device_id)
                return True
            
            self._track_failed_attempt(device_id)
            return False
        
        except ValueError:
            logging.warning(f"Authentication attempt for unknown device: {device_id}")
            return False

    def _track_failed_attempt(self, device_id: str):





        if device_id not in self._failed_attempts:
            self._failed_attempts[device_id] = 1
        else:
            self._failed_attempts[device_id] += 1
        

        if self._failed_attempts[device_id] > 5:
            logging.warning(f"Multiple failed authentication attempts for device: {device_id}")

    def device_access_required(self, func):






        @wraps(func)
        def wrapper(device_id: str, *args, **kwargs):
            if device_id not in self._authenticated_devices:
                logging.warning(f"Unauthorized access attempt for device {device_id}")
                raise PermissionError("Device not authenticated")
            return func(device_id, *args, **kwargs)
        return wrapper

    def clear_device_session(self, device_id: str):





        self._authenticated_devices.discard(device_id)
        self._failed_attempts.pop(device_id, None)