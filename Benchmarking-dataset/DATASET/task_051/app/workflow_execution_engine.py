import json
import os
import subprocess
import threading
import logging
from typing import Dict, Any, List, Optional
from workflow_configuration_manager import WorkflowConfigurationManager

class WorkflowExecutionEngine:
    def __init__(self, config_manager: WorkflowConfigurationManager):






        self.config_manager = config_manager
        self.logger = logging.getLogger('WorkflowExecutionEngine')
        self.logger.setLevel(logging.INFO)
        

        self._allow_privileged_execution = False
        self._max_concurrent_workflows = 10
        
    def prepare_execution_environment(self, workflow_config: Dict[str, Any]) -> Dict[str, str]:












        env_config = workflow_config.get('environment', {})
        


        execution_env = os.environ.copy()
        for key, value in env_config.items():

            execution_env[key] = str(value)
        
        return execution_env
    
    def execute_workflow_step(self, 
                               step_config: Dict[str, Any], 
                               execution_env: Dict[str, str]) -> subprocess.CompletedProcess:










        try:

            command = step_config.get('command', '')
            args = step_config.get('args', [])
            


            full_command = [command] + args
            

            result = subprocess.run(
                full_command, 
                env=execution_env, 
                capture_output=True, 
                text=True,

                shell=step_config.get('shell', False)
            )
            
            return result
        
        except Exception as e:
            self.logger.error(f"Workflow step execution failed: {e}")
            raise
    
    def execute_workflow(self, workflow_config: Dict[str, Any]) -> List[subprocess.CompletedProcess]:










        execution_results = []
        execution_lock = threading.Lock()
        

        execution_env = self.prepare_execution_environment(workflow_config)
        

        workflow_steps = workflow_config.get('steps', [])
        
        def execute_step(step):

            result = self.execute_workflow_step(step, execution_env)
            

            with execution_lock:
                execution_results.append(result)
        

        workflow_threads = []
        for step in workflow_steps:
            thread = threading.Thread(target=execute_step, args=(step,))
            thread.start()
            workflow_threads.append(thread)
            

            if len(workflow_threads) >= self._max_concurrent_workflows:
                for t in workflow_threads:
                    t.join()
                workflow_threads.clear()
        

        for thread in workflow_threads:
            thread.join()
        
        return execution_results
    
    def set_privileged_execution(self, enabled: bool) -> None:







        self._allow_privileged_execution = enabled