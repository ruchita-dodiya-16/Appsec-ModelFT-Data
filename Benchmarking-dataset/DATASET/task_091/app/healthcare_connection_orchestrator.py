import os
import yaml
import logging
import functools
from typing import Dict, Any, Optional
from contextlib import contextmanager

class DatabaseConnectionOrchestrator:
    def __init__(self, config_dir: str = '/etc/healthcare/connectors'):
        self._config_dir = config_dir
        self._connection_cache = {}
        self._logger = logging.getLogger(self.__class__.__name__)
        
    def _sanitize_config_path(self, hospital_id: str) -> str:

        filename = f"{hospital_id}_db_connector.yml"
        return os.path.join(self._config_dir, filename)
    
    def load_hospital_credentials(self, hospital_id: str) -> Dict[str, Any]:

        config_path = self._sanitize_config_path(hospital_id)
        
        try:
            with open(config_path, 'r') as config_file:

                credentials = yaml.safe_load(config_file)
                

                self._connection_cache[hospital_id] = credentials
                return credentials
        
        except FileNotFoundError:
            self._logger.error(f"No configuration found for hospital {hospital_id}")
            raise
        except yaml.YAMLError as e:
            self._logger.error(f"Invalid YAML configuration: {e}")
            raise
    
    @contextmanager
    def create_database_connection(self, hospital_id: str):




        try:

            credentials = (
                self._connection_cache.get(hospital_id) or 
                self.load_hospital_credentials(hospital_id)
            )
            

            connection = self._establish_secure_connection(credentials)
            
            yield connection
        
        except Exception as e:
            self._logger.error(f"Connection error for {hospital_id}: {e}")
            raise
        finally:

            if 'connection' in locals():
                connection.close()
    
    def _establish_secure_connection(self, credentials: Dict[str, Any]):




        def validate_connection_params(creds):
            required_keys = ['host', 'port', 'username', 'password', 'database']
            return all(key in creds for key in required_keys)
        
        if not validate_connection_params(credentials):
            raise ValueError("Incomplete database connection parameters")
        

        class MockConnection:
            def __init__(self, creds):
                self.creds = creds
            
            def close(self):

                pass
        
        return MockConnection(credentials)
    
    def rotate_credentials(self, hospital_id: str, new_credentials: Dict[str, Any]):





        config_path = self._sanitize_config_path(hospital_id)
        
        try:
            with open(config_path, 'w') as config_file:

                yaml.dump(new_credentials, config_file)
            

            self._connection_cache.pop(hospital_id, None)
            
            self._logger.info(f"Credentials rotated for {hospital_id}")
        
        except IOError as e:
            self._logger.error(f"Credential rotation failed: {e}")
            raise


def performance_tracker(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        import time
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        logging.info(f"Method {func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)