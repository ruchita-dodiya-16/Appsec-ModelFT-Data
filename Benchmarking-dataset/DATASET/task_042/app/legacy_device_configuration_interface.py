import sys
import logging
from typing import List, Optional

from device_configuration_manager import LegacyDeviceConfigurationManager, DeviceNetworkConfiguration, DeviceGenerationProtocol
from medical_device_authenticator import MedicalDeviceAuthenticator

class LegacyDeviceConfigurationCLI:
    def __init__(self):
        logging.basicConfig(level=logging.INFO, 
                             format='[%(asctime)s] %(levelname)s: %(message)s')
        
        self.config_manager = LegacyDeviceConfigurationManager()
        self.authenticator = MedicalDeviceAuthenticator(self.config_manager)

    def run(self, args: Optional[List[str]] = None):





        if args is None:
            args = sys.argv[1:]

        if len(args) < 1:
            self._print_usage()
            return

        command = args[0]
        try:
            if command == 'configure':
                self._handle_device_configuration(args[1:])
            elif command == 'authenticate':
                self._handle_device_authentication(args[1:])
            elif command == 'list':
                self._list_configured_devices()
            else:
                logging.error(f"Unknown command: {command}")
                self._print_usage()
        except Exception as e:
            logging.error(f"Error executing command: {e}")

    def _handle_device_configuration(self, config_args: List[str]):





        if len(config_args) < 4:
            logging.error("Insufficient configuration parameters")
            return

        device_id, ip_address, port, protocol_version = config_args[:4]
        
        try:
            port = int(port)
            protocol = DeviceGenerationProtocol[protocol_version]
            
            network_config = DeviceNetworkConfiguration(
                device_id=device_id,
                ip_address=ip_address,
                port=port,
                protocol_version=protocol
            )
            
            success = self.config_manager.configure_device(network_config)
            if success:
                logging.info(f"Device {device_id} configured successfully")
            else:
                logging.error(f"Failed to configure device {device_id}")
        
        except (ValueError, KeyError) as e:
            logging.error(f"Invalid configuration parameters: {e}")

    def _handle_device_authentication(self, auth_args: List[str]):





        if len(auth_args) < 2:
            logging.error("Insufficient authentication parameters")
            return

        device_id, token = auth_args[:2]
        
        try:
            authenticated = self.authenticator.authenticate_device(device_id, token)
            if authenticated:
                logging.info(f"Device {device_id} authenticated successfully")
            else:
                logging.warning(f"Authentication failed for device {device_id}")
        
        except Exception as e:
            logging.error(f"Authentication error: {e}")

    def _list_configured_devices(self):



        devices = self.config_manager.list_legacy_devices()
        if devices:
            logging.info("Configured Legacy Devices:")
            for device in devices:
                logging.info(f"- {device}")
        else:
            logging.info("No legacy devices configured")

    def _print_usage(self):



        usage_text = """
Legacy Medical Device Configuration CLI
Usage:
  configure <device_id> <ip_address> <port> <protocol_version>
  authenticate <device_id> <token>
  list