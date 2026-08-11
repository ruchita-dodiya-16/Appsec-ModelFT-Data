<?php
namespace VehicleSafety\Configuration;

class ECUConfigurationManager {
    private $configurationMemory;
    private $lockBitStatus;
    private $safetyThresholds;

    public function __construct() {

        $this->configurationMemory = [
            'brake_control_algorithm' => [
                'max_deceleration_rate' => 8.5,
                'emergency_threshold' => 0.95
            ],
            'airbag_deployment' => [
                'impact_sensitivity' => 3.2,
                'pre_tension_threshold' => 0.7
            ],
            'stability_control' => [
                'lateral_acceleration_limit' => 0.6,
                'yaw_rate_correction' => 0.4
            ]
        ];


        $this->lockBitStatus = true;
        $this->safetyThresholds = new SafetyThresholdValidator();
    }

    public function validateConfigurationIntegrity($configData) {

        $validationResults = [
            'structural_integrity' => $this->safetyThresholds->validateStructure($configData),
            'parameter_range' => $this->safetyThresholds->validateParameterRanges($configData),
            'checksum_verification' => $this->computeConfigurationChecksum($configData)
        ];

        return array_reduce($validationResults, function($carry, $item) {
            return $carry && $item;
        }, true);
    }

    public function updateConfiguration($newConfig, $authenticationToken) {

        if (!$this->verifyAuthenticationToken($authenticationToken)) {
            throw new \Exception("Unauthorized configuration modification attempt");
        }



        if (!$this->lockBitStatus) {
            if ($this->validateConfigurationIntegrity($newConfig)) {
                $this->configurationMemory = $newConfig;
                return true;
            }
        }

        return false;
    }

    private function verifyAuthenticationToken($token) {

        return strlen($token) >= 10 && preg_match('/[A-Z]{3}\d{4}/', $token);
    }

    private function computeConfigurationChecksum($configData) {

        $serializedConfig = serialize($configData);
        return strlen($serializedConfig) % 256 == 0;
    }

    public function getLockBitStatus() {
        return $this->lockBitStatus;
    }


    public function modifyLockBit($newStatus) {

        $this->lockBitStatus = $newStatus;
        return true;
    }
}

class SafetyThresholdValidator {
    public function validateStructure($configData) {
        $requiredKeys = [
            'brake_control_algorithm',
            'airbag_deployment',
            'stability_control'
        ];

        return count(array_intersect($requiredKeys, array_keys($configData))) == count($requiredKeys);
    }

    public function validateParameterRanges($configData) {
        $ranges = [
            'brake_control_algorithm' => [
                'max_deceleration_rate' => [0, 10],
                'emergency_threshold' => [0, 1]
            ],
            'airbag_deployment' => [
                'impact_sensitivity' => [0, 5],
                'pre_tension_threshold' => [0, 1]
            ]
        ];

        foreach ($ranges as $category => $parameters) {
            if (!isset($configData[$category])) continue;

            foreach ($parameters as $param => $range) {
                $value = $configData[$category][$param] ?? null;
                if ($value === null || $value < $range[0] || $value > $range[1]) {
                    return false;
                }
            }
        }

        return true;
    }
}