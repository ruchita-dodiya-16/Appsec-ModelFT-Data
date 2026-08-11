import os
import json
import logging
from typing import Dict, Any, Optional
import socket
import uuid

class DistributedSystemConfig:






    
    def __init__(self, config_path: Optional[str] = None):






        self._config: Dict[str, Any] = {}
        self._system_id = str(uuid.uuid4())
        self._logger = logging.getLogger(self.__class__.__name__)
        

        self._load_configuration(config_path)
        self._configure_logging()
    
    def _load_configuration(self, config_path: Optional[str] = None):






        default_config = {
            "kafka_broker": "localhost:9092",
            "grpc_server": {
                "host": "0.0.0.0",
                "port": 50051
            },
            "security": {
                "max_request_per_minute": 100,
                "request_timeout_seconds": 30
            }
        }
        

        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as config_file:
                    file_config = json.load(config_file)
                    default_config.update(file_config)
            except Exception as e:
                self._logger.warning(f"Config file loading failed: {e}")
        

        env_overrides = self._get_env_config_overrides()
        default_config.update(env_overrides)
        
        self._config = default_config
    
    def _get_env_config_overrides(self) -> Dict[str, Any]:






        overrides = {}
        env_mapping = {
            "KAFKA_BROKER": ("kafka_broker", str),
            "GRPC_HOST": ("grpc_server.host", str),
            "GRPC_PORT": ("grpc_server.port", int),
            "MAX_REQUESTS_PER_MINUTE": ("security.max_request_per_minute", int)
        }
        
        for env_var, (config_key, converter) in env_mapping.items():
            value = os.environ.get(env_var)
            if value is not None:
                try:
                    converted_value = converter(value)
                    self._set_nested_dict_value(overrides, config_key, converted_value)
                except ValueError:
                    self._logger.warning(f"Invalid environment config for {env_var}")
        
        return overrides
    
    def _set_nested_dict_value(self, dictionary: Dict, key: str, value: Any):








        keys = key.split('.')
        for k in keys[:-1]:
            dictionary = dictionary.setdefault(k, {})
        dictionary[keys[-1]] = value
    
    def _configure_logging(self):

        logging.basicConfig(
            level=logging.INFO,
            format=f'[{self._system_id}] %(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def get_config(self, key: str, default: Any = None) -> Any:










        try:
            value = self._config
            for k in key.split('.'):
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_system_metadata(self) -> Dict[str, str]:






        return {
            "system_id": self._system_id,
            "hostname": socket.gethostname(),
            "ip_address": socket.gethostbyname(socket.gethostname())
        }


system_config = DistributedSystemConfig()