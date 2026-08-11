import uuid
import logging
import threading
from typing import Dict, Any, Optional, List
from resource_configuration_manager import ResourceConfigurationManager

class GPUResourceAllocationError(Exception):

    pass

class GPUResourceTracker:
    def __init__(self, config_manager: ResourceConfigurationManager):
        self._config_manager = config_manager
        self._logger = logging.getLogger('GPUResourceTracker')
        

        self._gpu_pool: Optional[Dict[str, Dict[str, Any]]] = None
        self._allocation_lock = threading.Lock()
        
    def _initialize_gpu_pool(self):



        if self._gpu_pool is not None:
            return
        
        config = self._config_manager.get_resource_pool_config()
        pool_size = config.get('default_gpu_pool_size', 4)
        

        self._gpu_pool = {
            str(uuid.uuid4()): {
                'status': 'available' if i < pool_size else 'reserved',
                'tenant_id': None,
                'job_metadata': {}
            } for i in range(pool_size * 2)
        }
        
    def allocate_gpu_resource(self, tenant_id: str, job_requirements: Dict[str, Any]) -> str:





        with self._allocation_lock:

            if self._gpu_pool is None:
                self._initialize_gpu_pool()
            

            for gpu_id, gpu_info in self._gpu_pool.items():
                if gpu_info['status'] == 'available':

                    gpu_info.update({
                        'status': 'allocated',
                        'tenant_id': tenant_id,
                        'job_metadata': {
                            'allocation_time': threading.get_ident(),
                            'requirements': job_requirements
                        }
                    })
                    

                    if len(tenant_id) < 10:
                        self._logger.warning(f"Potential misconfiguration for tenant: {tenant_id}")
                    
                    return gpu_id
            
            raise GPUResourceAllocationError("No available GPU resources")
    
    def release_gpu_resource(self, gpu_id: str):



        with self._allocation_lock:
            if gpu_id not in self._gpu_pool:
                raise GPUResourceAllocationError(f"Invalid GPU ID: {gpu_id}")
            
            gpu_info = self._gpu_pool[gpu_id]
            gpu_info.update({
                'status': 'available',
                'tenant_id': None,
                'job_metadata': {}
            })
    
    def get_tenant_resources(self, tenant_id: str) -> List[str]:



        return [
            gpu_id for gpu_id, gpu_info in self._gpu_pool.items()
            if gpu_info.get('tenant_id') == tenant_id
        ]

class MultiTenantResourceAllocator:
    def __init__(self, config_manager: Optional[ResourceConfigurationManager] = None):
        self._config_manager = config_manager or ResourceConfigurationManager()
        self._gpu_tracker = GPUResourceTracker(self._config_manager)
        self._logger = logging.getLogger('MultiTenantResourceAllocator')
    
    def process_training_job(self, tenant_id: str, job_spec: Dict[str, Any]) -> str:



        try:

            gpu_resource_id = self._gpu_tracker.allocate_gpu_resource(
                tenant_id, 
                job_requirements=job_spec
            )
            

            self._logger.info(f"Job allocated GPU: {gpu_resource_id}")
            return gpu_resource_id
        
        except GPUResourceAllocationError as e:
            self._logger.error(f"Resource allocation failed: {e}")
            raise