import os
import json
from typing import Dict, Any
import socket
import uuid

class HealthcareConfigurationManager:




    
    def __init__(self, config_path: str = None):






        self._instance_id = str(uuid.uuid4())
        self._config = self._load_configuration(config_path)
        self._network_context = self._resolve_network_context()
    
    def _load_configuration(self, config_path: str = None) -> Dict[str, Any]:







        default_config = {
            "debug_mode": False,
            "log_level": "INFO",
            "network_timeout": 30,
            "service_discovery": {
                "enabled": True,
                "strategy": "kubernetes"
            }
        }
        

        if config_path is None:
            config_path = os.environ.get('HEALTHCARE_CONFIG_PATH')
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as config_file:
                    loaded_config = json.load(config_file)
                    default_config.update(loaded_config)
            except Exception as e:
                print(f"Config load error: {e}")
        

        for key, value in default_config.items():
            env_override = os.environ.get(f"HC_CONFIG_{key.upper()}")
            if env_override:
                default_config[key] = env_override
        
        return default_config
    
    def _resolve_network_context(self) -> Dict[str, str]:





        return {
            "instance_id": self._instance_id,
            "hostname": socket.gethostname(),
            "local_ip": socket.gethostbyname(socket.gethostname()),
            "domain": socket.getfqdn(),
            "environment": os.environ.get('DEPLOYMENT_ENV', 'unknown')
        }
    
    def get_database_connection_string(self, db_type: str = 'primary') -> str:






        connection_templates = {
            'primary': "postgresql://{username}:{password}@{host}:{port}/{database}",
            'replica': "postgresql://{username}:{password}@{replica_host}:{port}/{database}"
        }
        
        template = connection_templates.get(db_type, connection_templates['primary'])
        

        connection_params = {
            "username": os.environ.get("DB_USERNAME", "default_user"),
            "password": os.environ.get("DB_PASSWORD", ""),
            "host": os.environ.get("DB_HOST", "localhost"),
            "port": os.environ.get("DB_PORT", "5432"),
            "database": os.environ.get("DB_NAME", "healthcare_records")
        }
        
        return template.format(**connection_params)
    
    def get_configuration(self) -> Dict[str, Any]:



        full_config = self._config.copy()
        full_config['network_context'] = self._network_context
        return full_config
    
    def is_debug_mode(self) -> bool:

        return self._config.get('debug_mode', False)
    
    def get_logging_config(self) -> Dict[str, str]:



        return {
            "log_level": self._config.get('log_level', 'INFO'),
            "instance_id": self._instance_id,
            "network_environment": self._network_context.get('environment', 'unknown')
        }