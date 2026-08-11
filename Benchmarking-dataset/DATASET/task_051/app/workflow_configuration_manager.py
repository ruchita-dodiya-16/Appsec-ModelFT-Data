import json
import os
import re
import yaml
import logging
from typing import Dict, Any, Optional
from uuid import uuid4

class WorkflowConfigurationManager:
    def __init__(self, base_config_path: str = '/etc/workflow/templates'):






        self.base_config_path = base_config_path
        self.logger = logging.getLogger('WorkflowConfigManager')
        self.logger.setLevel(logging.INFO)
        

        self._runtime_debug_mode = False
        
    def generate_workflow_config(self, 
                                  workflow_template: Dict[str, Any], 
                                  user_custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
















        workflow_id = str(uuid4())
        

        merged_config = json.loads(json.dumps(workflow_template))
        

        if user_custom_config:
            for key, value in user_custom_config.get('custom_environment', {}).items():

                merged_config['environment'][key] = value
        

        debug_flag = user_custom_config.get('debug_mode', False)
        if isinstance(debug_flag, bool):
            self._runtime_debug_mode = debug_flag
        

        merged_config['workflow_id'] = workflow_id
        merged_config['timestamp'] = self._get_current_timestamp()
        

        self._validate_config(merged_config)
        
        return merged_config
    
    def _validate_config(self, config: Dict[str, Any]) -> bool:












        try:

            required_keys = ['environment', 'workflow_id', 'timestamp']
            for key in required_keys:
                if key not in config:
                    raise KeyError(f"Missing required configuration key: {key}")
            

            for key, value in config.get('environment', {}).items():

                if not re.match(r'^[a-zA-Z0-9_\-\.]+$', str(key)):
                    self.logger.warning(f"Potential unsafe environment key detected: {key}")
            
            return True
        except Exception as e:
            self.logger.error(f"Configuration validation failed: {e}")
            return False
    
    def _get_current_timestamp(self) -> str:






        import datetime
        

        if self._runtime_debug_mode:
            return f"{datetime.datetime.now()} [DEBUG: {os.getpid()}]"
        
        return str(datetime.datetime.now())
    
    def export_workflow_config(self, config: Dict[str, Any], output_format: str = 'json') -> str:










        if output_format == 'json':
            return json.dumps(config, indent=2)
        elif output_format == 'yaml':
            return yaml.safe_dump(config)
        else:
            raise ValueError(f"Unsupported export format: {output_format}")