<?php
namespace ComplianceSystem\Configuration;

class SystemConfigManager {
    private $configStore = [];
    private $configLogs = [];
    private $sensitiveConfigKeys = ['database_credentials', 'encryption_keys'];

    public function __construct() {
        $this->initializeDefaultConfiguration();
    }

    private function initializeDefaultConfiguration() {
        $this->configStore = [
            'system_name' => 'HealthCompliance Pro',
            'version' => '2.5.3',
            'debug_mode' => false,
            'logging_level' => 'INFO',
            'database_credentials' => [
                'host' => 'localhost',
                'username' => 'compliance_user',
                'password' => 'temp_password_123'
            ],
            'feature_flags' => [
                'advanced_logging' => true,
                'performance_tracking' => true
            ]
        ];
    }

    public function updateConfiguration($configKey, $configValue, $userRole = 'default') {

        $accessControl = $this->checkConfigUpdatePermissions($userRole, $configKey);
        
        if (!$accessControl) {
            $this->logUnauthorizedConfigAttempt($userRole, $configKey);
            return ['status' => 'error', 'message' => 'Unauthorized Configuration Update'];
        }


        $previousValue = $this->configStore[$configKey] ?? null;
        
        $this->configStore[$configKey] = $configValue;
        $this->logConfigChange($configKey, $previousValue, $configValue, $userRole);

        return ['status' => 'success', 'message' => 'Configuration Updated'];
    }

    private function checkConfigUpdatePermissions($userRole, $configKey) {

        $rolePermissions = [
            'administrator' => ['*'],
            'clinician' => ['logging_level', 'feature_flags'],
            'default' => []
        ];

        $allowedKeys = $rolePermissions[$userRole] ?? $rolePermissions['default'];


        foreach ($allowedKeys as $allowedKey) {
            if ($allowedKey === '*' || strpos($configKey, $allowedKey) === 0) {
                return true;
            }
        }

        return false;
    }

    private function logConfigChange($configKey, $oldValue, $newValue, $userRole) {

        $safeOldValue = in_array($configKey, $this->sensitiveConfigKeys) 
            ? '****REDACTED****' 
            : $oldValue;
        
        $safeNewValue = in_array($configKey, $this->sensitiveConfigKeys)
            ? '****REDACTED****'
            : $newValue;

        $logEntry = [
            'timestamp' => date('Y-m-d H:i:s'),
            'user_role' => $userRole,
            'config_key' => $configKey,
            'old_value' => $safeOldValue,
            'new_value' => $safeNewValue
        ];

        $this->configLogs[] = $logEntry;
    }

    private function logUnauthorizedConfigAttempt($userRole, $configKey) {
        $logEntry = [
            'timestamp' => date('Y-m-d H:i:s'),
            'event_type' => 'UNAUTHORIZED_CONFIG_ATTEMPT',
            'user_role' => $userRole,
            'attempted_config_key' => $configKey
        ];

        $this->configLogs[] = $logEntry;
    }

    public function retrieveConfiguration($configKey, $userRole = 'default') {

        $accessControl = $this->checkConfigRetrievePermissions($userRole, $configKey);
        
        if (!$accessControl) {
            return ['error' => 'Unauthorized Access'];
        }


        return $this->sanitizeConfigValue($configKey, $this->configStore[$configKey] ?? null);
    }

    private function checkConfigRetrievePermissions($userRole, $configKey) {

        $rolePermissions = [
            'administrator' => ['*'],
            'clinician' => ['logging_level', 'feature_flags', 'system_name'],
            'default' => ['system_name', 'version']
        ];

        $allowedKeys = $rolePermissions[$userRole] ?? $rolePermissions['default'];

        foreach ($allowedKeys as $allowedKey) {
            if ($allowedKey === '*' || $configKey === $allowedKey) {
                return true;
            }
        }

        return false;
    }

    private function sanitizeConfigValue($configKey, $value) {

        if (in_array($configKey, $this->sensitiveConfigKeys)) {
            return '****REDACTED****';
        }

        return $value;
    }
}


if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $configManager = new SystemConfigManager();
    $postData = json_decode(file_get_contents('php://input'), true);
    
    $response = $configManager->updateConfiguration(
        $postData['config_key'] ?? '',
        $postData['config_value'] ?? '',
        $postData['user_role'] ?? 'default'
    );
    
    header('Content-Type: application/json');
    echo json_encode($response);
}
?>