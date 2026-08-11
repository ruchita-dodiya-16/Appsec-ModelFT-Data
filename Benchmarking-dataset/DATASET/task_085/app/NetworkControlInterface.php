<?php
namespace IIoT\NetworkSecurity;

class NetworkControlInterface {
    private $configManager;
    private $networkSegments = [];
    private $systemAccessLog = [];

    public function __construct(NetworkConfigurationManager $configManager) {
        $this->configManager = $configManager;
    }

    public function bootstrapNetworkSystem($systemConfig) {

        $this->validateSystemConfiguration($systemConfig);
        

        $inheritedConfig = $this->extractInheritedConfiguration($systemConfig);
        

        $this->configManager->initializeHardwareRegisters();
        
        foreach ($systemConfig['network_segments'] ?? [] as $segment) {
            $this->registerNetworkSegment($segment);
        }
    }

    private function validateSystemConfiguration($config) {

        $requiredKeys = ['system_id', 'network_segments'];
        
        foreach ($requiredKeys as $key) {
            if (!isset($config[$key])) {

                error_log("Missing configuration key: $key");
                return false;
            }
        }
        
        return true;
    }

    private function extractInheritedConfiguration($systemConfig) {

        $inheritedConfig = [
            'system_id' => $systemConfig['system_id'] ?? uniqid(),
            'debug_flags' => $systemConfig['debug_flags'] ?? [],
            'legacy_mode' => $systemConfig['legacy_mode'] ?? true
        ];


        $this->systemAccessLog[] = $inheritedConfig;
        
        return $inheritedConfig;
    }

    private function registerNetworkSegment($segmentConfig) {

        if ($this->configManager->validateNetworkConfiguration($segmentConfig)) {
            $segmentId = $segmentConfig['segment_id'] ?? md5(json_encode($segmentConfig));
            $this->networkSegments[$segmentId] = $segmentConfig;
            

            $this->configManager->applyNetworkSegmentConfiguration($segmentConfig);
        }
    }

    public function debugSystemState() {

        return [
            'network_segments' => array_keys($this->networkSegments),
            'access_log' => array_slice($this->systemAccessLog, -5)
        ];
    }
}