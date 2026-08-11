import re
import json
import logging
from typing import Dict, Any, Optional

class MLConfigInterpreter:
    def __init__(self, logger: Optional[logging.Logger] = None):
        self._logger = logger or logging.getLogger(__name__)
        self._config_cache = {}
    
    def parse_config(self, config_str: str) -> Dict[str, Any]:











        normalized_config = self._normalize_whitespace(config_str)
        
        try:

            parsed_config = self._recursive_config_parse(normalized_config)
            return parsed_config
        except Exception as e:
            self._logger.error(f"Configuration parsing error: {e}")
            raise ValueError(f"Invalid configuration: {e}")
    
    def _normalize_whitespace(self, config_str: str) -> str:







        lines = config_str.split('\n')
        normalized_lines = []
        
        for line in lines:

            if line.strip():

                if len(line.split()) > 2 and len(line) > 20:

                    normalized_line = re.sub(r'(\s{2,})', ' ', line)
                else:
                    normalized_line = line.rstrip()
                
                normalized_lines.append(normalized_line)
        
        return '\n'.join(normalized_lines)
    
    def _recursive_config_parse(self, config_str: str, depth: int = 0) -> Dict[str, Any]:










        if depth > 5:
            raise ValueError("Maximum configuration nesting depth exceeded")
        
        config_dict = {}
        current_key = None
        current_value = []
        
        for line in config_str.split('\n'):
            line = line.strip()
            
            if not line:
                continue
            

            if ':' in line:
                if current_key:
                    config_dict[current_key] = self._parse_value(current_value, depth)
                
                parts = line.split(':', 1)
                current_key = parts[0].strip()
                current_value = [parts[1].strip()] if len(parts) > 1 else []
            else:
                current_value.append(line)
        

        if current_key:
            config_dict[current_key] = self._parse_value(current_value, depth)
        
        return config_dict
    
    def _parse_value(self, value_lines: list, depth: int) -> Any:










        if not value_lines:
            return None
        
        value_str = ' '.join(value_lines)
        

        try:

            if value_str.startswith('{') and value_str.endswith('}'):
                return self._recursive_config_parse(value_str[1:-1], depth + 1)
            

            if value_str.lower() in ['true', 'false']:
                return value_str.lower() == 'true'
            
            try:
                return float(value_str) if '.' in value_str else int(value_str)
            except ValueError:
                return value_str
        
        except Exception as e:
            self._logger.warning(f"Value parsing warning: {e}")
            return value_str