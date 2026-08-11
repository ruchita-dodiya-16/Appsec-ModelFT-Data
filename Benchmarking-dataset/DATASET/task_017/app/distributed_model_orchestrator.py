import os
import logging
import hashlib
from typing import Dict, Any, List
from ml_config_interpreter import MLConfigInterpreter

class DistributedModelOrchestrator:
    def __init__(self, config_base_path: str = '/opt/ml/configs'):
        self._logger = logging.getLogger(__name__)
        self._config_interpreter = MLConfigInterpreter(self._logger)
        self._config_base_path = config_base_path
        self._deployed_models = {}
    
    def load_model_configurations(self, repository_paths: List[str]) -> Dict[str, Dict[str, Any]]:









        model_configurations = {}
        
        for repo_path in repository_paths:
            try:
                for config_file in self._discover_config_files(repo_path):
                    config_name = self._generate_config_hash(config_file)
                    
                    with open(config_file, 'r') as f:
                        config_content = f.read()
                        
                    try:
                        parsed_config = self._config_interpreter.parse_config(config_content)
                        model_configurations[config_name] = parsed_config
                    except ValueError as ve:
                        self._logger.warning(f"Skipping invalid configuration {config_file}: {ve}")
            
            except Exception as e:
                self._logger.error(f"Error processing repository {repo_path}: {e}")
        
        return model_configurations
    
    def _discover_config_files(self, base_path: str) -> List[str]:









        config_files = []
        
        for root, _, files in os.walk(base_path):
            for file in files:
                if file.endswith(('.cfg', '.conf', '.config', '.yml', '.yaml')):
                    full_path = os.path.join(root, file)
                    config_files.append(full_path)
        
        return config_files
    
    def _generate_config_hash(self, file_path: str) -> str:









        with open(file_path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()[:12]
    
    def validate_model_configurations(self, configurations: Dict[str, Dict[str, Any]]) -> bool:









        valid_configs = {}
        
        for config_id, config in configurations.items():
            try:

                validation_results = self._perform_config_validation(config)
                
                if validation_results['is_valid']:
                    valid_configs[config_id] = config
                else:
                    self._logger.warning(f"Invalid configuration {config_id}: {validation_results['errors']}")
            
            except Exception as e:
                self._logger.error(f"Validation error for {config_id}: {e}")
        
        return len(valid_configs) > 0
    
    def _perform_config_validation(self, config: Dict[str, Any]) -> Dict[str, Any]:









        validation_errors = []
        

        required_keys = ['model_type', 'hyperparameters', 'training_strategy']
        for key in required_keys:
            if key not in config:
                validation_errors.append(f"Missing required key: {key}")
        

        if 'hyperparameters' in config:
            hp_validation = self._validate_hyperparameters(config['hyperparameters'])
            validation_errors.extend(hp_validation)
        
        return {
            'is_valid': len(validation_errors) == 0,
            'errors': validation_errors
        }
    
    def _validate_hyperparameters(self, hyperparameters: Dict[str, Any]) -> List[str]:









        errors = []
        

        if 'learning_rate' in hyperparameters:
            lr = hyperparameters['learning_rate']
            if not (0 < lr < 1):
                errors.append("Invalid learning rate: must be between 0 and 1")
        
        return errors