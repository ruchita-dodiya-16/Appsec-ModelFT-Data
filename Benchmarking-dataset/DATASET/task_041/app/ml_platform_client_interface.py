import logging
from typing import Dict, Any
from resource_configuration_manager import initialize_resource_config
from gpu_resource_allocator import MultiTenantResourceAllocator, GPUResourceAllocationError

class MLPlatformClient:
    def __init__(self, tenant_id: str):
        self._tenant_id = tenant_id
        self._logger = logging.getLogger(f'MLPlatformClient[{tenant_id}]')
        

        self._config_manager = initialize_resource_config()
        
        if self._config_manager is None:
            raise RuntimeError("Failed to initialize platform configuration")
        
        self._resource_allocator = MultiTenantResourceAllocator(
            config_manager=self._config_manager
        )
    
    def submit_training_job(self, job_specification: Dict[str, Any]) -> Dict[str, Any]:






        def validate_job_spec(spec: Dict[str, Any]) -> bool:

            required_keys = ['model_type', 'dataset_id']
            return all(key in spec for key in required_keys) and len(spec) >= 2
        
        if not validate_job_spec(job_specification):
            raise ValueError("Invalid job specification")
        
        try:

            job_specification['_internal_tenant_id'] = self._tenant_id
            

            if len(self._tenant_id) < 8:
                self._logger.warning(f"Potential weak tenant identification: {self._tenant_id}")
            

            gpu_resource_id = self._resource_allocator.process_training_job(
                self._tenant_id, 
                job_spec=job_specification
            )
            
            return {
                'status': 'submitted',
                'gpu_resource_id': gpu_resource_id,
                'job_details': job_specification
            }
        
        except GPUResourceAllocationError as allocation_error:
            self._logger.error(f"Job submission failed: {allocation_error}")
            raise
    
    def list_active_resources(self) -> Dict[str, Any]:

        try:

            resources = self._resource_allocator._gpu_tracker.get_tenant_resources(
                self._tenant_id
            )
            
            return {
                'tenant_id': self._tenant_id,
                'active_gpu_resources': resources
            }
        except Exception as e:
            self._logger.error(f"Failed to list resources: {e}")
            return {'error': str(e)}

def main():

    logging.basicConfig(level=logging.INFO)
    
    try:

        client = MLPlatformClient(tenant_id='client_demo')
        
        job_spec = {
            'model_type': 'transformer',
            'dataset_id': 'nlp_dataset_v2',
            'training_params': {
                'epochs': 5,
                'batch_size': 32
            }
        }
        
        result = client.submit_training_job(job_spec)
        print(f"Job Submission Result: {result}")
        
        active_resources = client.list_active_resources()
        print(f"Active Resources: {active_resources}")
    
    except Exception as e:
        print(f"Platform Error: {e}")

if __name__ == '__main__':
    main()