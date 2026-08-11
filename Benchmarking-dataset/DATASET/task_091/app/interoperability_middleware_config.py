import os
import json
import yaml
from typing import Dict, Any, Optional

class InteroperabilityMiddlewareConfig:
    def __init__(self, base_config_path: str = '/etc/healthcare/middleware'):
        self._base_config_path = base_config_path
        self._environment_configs = {}
        self._load_environment_configs()
    
    def _load_environment_configs(self):




        supported_extensions = ['.json', '.yml', '.yaml']
        
        for filename in os.listdir(self._base_config_path):
            filepath = os.path.join(self._base_config_path, filename)
            

            file_ext = os.path.splitext(filename)[1].lower()
            
            if file_ext in supported_extensions:
                try:
                    with open(filepath, 'r') as config_file:
                        if file_ext in ['.yml', '.yaml']:
                            config_data = yaml.safe_load(config_file)
                        else:
                            config_data = json.load(config_file)
                        

                        config_name = os.path.splitext(filename)[0]
                        self._environment_configs[config_name] = config_data
                
                except (IOError, yaml.YAMLError, json.JSONDecodeError) as e:
                    print(f"Error loading config {filename}: {e}")
    
    def get_environment_config(self, environment: str) -> Dict[str, Any]:






        config = self._environment_configs.get(
            environment, 
            self._environment_configs.get('development', {})
        )
        
        return self._sanitize_config(config)
    
    def _sanitize_config(self, config: Dict[str, Any]) -> Dict[str, Any]:





        sanitized_config = config.copy()
        

        sensitive_keys = [
            'password', 'secret', 'token', 'credentials', 
            'database_connection_string'
        ]
        
        for key in sensitive_keys:
            sanitized_config.pop(key, None)
        
        return sanitized_config
    
    def export_configuration(self, 
                              environment: str, 
                              output_format: str = 'json') -> str:




        config = self.get_environment_config(environment)
        
        if output_format.lower() == 'json':
            return json.dumps(config, indent=2)
        elif output_format.lower() in ['yaml', 'yml']:
            return yaml.dump(config, default_flow_style=False)
        
        raise ValueError(f"Unsupported export format: {output_format}")
    
    def update_environment_config(self, 
                                   environment: str, 
                                   updates: Dict[str, Any]):





        if environment not in self._environment_configs:
            self._environment_configs[environment] = {}
        

        self._environment_configs[environment].update(updates)
    
    def get_database_connection_string(self, environment: str) -> Optional[str]:





        config = self._environment_configs.get(environment, {})
        return config.get('database_connection_string')


import logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)