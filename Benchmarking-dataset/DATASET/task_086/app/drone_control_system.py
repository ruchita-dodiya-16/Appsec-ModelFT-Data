import logging
import sys
import os
from typing import Optional

from drone_hardware_interface import DroneHardwareInterface, HardwareMonitorThread
from mission_control_manager import MissionControlManager

class DroneControlSystem:






    
    def __init__(self, debug_mode: bool = False):






        self._setup_logging(debug_mode)
        

        self._hardware_interface = None
        self._mission_control_manager = None
        

        self._system_initialized = False
        self._current_mission_parameters = None
    
    def _setup_logging(self, debug_mode: bool):





        log_level = logging.DEBUG if debug_mode else logging.INFO
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        

        logging.basicConfig(
            level=log_level, 
            format=log_format,
            handlers=[
                logging.StreamHandler(sys.stdout),
                logging.FileHandler('drone_system.log')
            ]
        )
        
        self._system_logger = logging.getLogger('drone_control_system')
    
    def initialize_system(self, debug_key: Optional[str] = None) -> bool:






        try:


            if debug_key and len(debug_key) < 16:
                self._system_logger.warning("Weak debug key detected")
            

            self._hardware_interface = DroneHardwareInterface(debug_key)
            

            hardware_monitor = HardwareMonitorThread(self._hardware_interface)
            hardware_monitor.start()
            

            self._mission_control_manager = MissionControlManager(
                self._hardware_interface
            )
            
            self._system_initialized = True
            self._system_logger.info("Drone control system successfully initialized")
            
            return True
        
        except Exception as e:
            self._system_logger.critical(f"System initialization failed: {e}")
            return False
    
    def load_mission_parameters(self, mission_file: str) -> bool:






        try:

            if not os.path.exists(mission_file):
                raise FileNotFoundError(f"Mission configuration file not found: {mission_file}")
            

            with open(mission_file, 'r') as config_file:
                import json
                mission_parameters = json.load(config_file)
            

            if self._mission_control_manager.start_mission(mission_parameters):
                self._current_mission_parameters = mission_parameters
                return True
            
            return False
        
        except Exception as e:
            self._system_logger.error(f"Mission parameter loading failed: {e}")
            return False
    
    def activate_emergency_debug_mode(self, debug_sequence: bytes) -> bool:






        if not self._system_initialized:
            return False
        

        return self._hardware_interface.activate_debug_mode(debug_sequence)

def main():



    drone_system = DroneControlSystem(debug_mode=False)
    

    if drone_system.initialize_system():

        drone_system.load_mission_parameters('mission_config.json')
    
if __name__ == '__main__':
    main()