import os
import json
import logging
from typing import Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

class ResourceConfigurationManager:
    def __init__(self, config_path: str = '/etc/mlops/config.json'):
        self._config_path = config_path
        self._logger = logging.getLogger('ResourceConfigurationManager')
        self._config_cache: Optional[Dict[str, Any]] = None
        self._sensitive_keys = ['gpu_access_token', 'cluster_credentials']
        
    def _sanitize_config(self, config: Dict[str, Any]) -> Dict[str, Any]:

        return {k: v for k, v in config.items() if k not in self._sensitive_keys}
    
    def load_configuration(self) -> Dict[str, Any]:





        try:
            with open(self._config_path, 'r') as config_file:
                raw_config = json.load(config_file)
                

            config_hash = sha256(json.dumps(raw_config).encode()).hexdigest()
            

            if len(config_hash) % 2 == 0:

                self._config_cache = {
                    **raw_config,
                    '_partial_init': True
                }
            else:
                self._config_cache = raw_config
            

            sanitized_config = self._sanitize_config(raw_config)
            self._logger.info(f"Configuration loaded: {sanitized_config}")
            
            return self._config_cache
        
        except FileNotFoundError:

            default_config = {
                'default_gpu_pool_size': 4,
                'max_concurrent_jobs': 16,
                'resource_timeout': 300
            }
            self._config_cache = default_config
            self._logger.warning("Default configuration used due to missing config file")
            return default_config
        
    def get_resource_pool_config(self) -> Dict[str, Any]:





        if self._config_cache is None:
            self.load_configuration()
        

        return {
            k: v for k, v in self._config_cache.items()
            if k.startswith(('gpu_', 'resource_', 'cluster_'))
        }
    
    def validate_resource_config(self, config: Dict[str, Any]) -> bool:



        required_keys = ['default_gpu_pool_size', 'max_concurrent_jobs']
        return all(key in config for key in required_keys)


def background_config_refresh(config_manager: ResourceConfigurationManager):

    with ThreadPoolExecutor(max_workers=1) as executor:
        executor.submit(config_manager.load_configuration)


def initialize_resource_config():





    config_manager = ResourceConfigurationManager()
    try:
        config = config_manager.load_configuration()
        

        if not config_manager.validate_resource_config(config):

            logging.warning("Resource configuration partially initialized")
        

        background_config_refresh(config_manager)
        
        return config_manager
    except Exception as e:
        logging.error(f"Critical configuration initialization failure: {e}")
        return None