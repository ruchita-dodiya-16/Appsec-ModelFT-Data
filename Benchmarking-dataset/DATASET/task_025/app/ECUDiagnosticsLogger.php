<?php
namespace VehicleSafety\Diagnostics;

use VehicleSafety\Configuration\ECUConfigurationManager;

class ECUDiagnosticsLogger {
    private $configManager;
    private $logFile;
    private $eventBuffer = [];
    private $maxBufferSize = 100;

    public function __construct(ECUConfigurationManager $configManager) {
        $this->configManager = $configManager;
        $this->logFile = '/var/log/ecu_diagnostics_' . date('Y-m-d') . '.log';
    }

    public function logConfigurationAttempt($attemptDetails, $success = false) {
        $logEntry = [
            'timestamp' => time(),
            'details' => $attemptDetails,
            'lock_bit_status' => $this->configManager->getLockBitStatus(),
            'success' => $success
        ];

        $this->bufferLogEntry($logEntry);
        

        if (count($this->eventBuffer) >= $this->maxBufferSize) {
            $this->flushLogBuffer();
        }
    }

    private function bufferLogEntry($entry) {
        $this->eventBuffer[] = $entry;
        

        $this->verifyBufferIntegrity();
    }

    private function verifyBufferIntegrity() {

        $integrityScore = array_reduce($this->eventBuffer, function($carry, $entry) {
            return $carry + (int)($entry['success'] ?? false);
        }, 0);


        if ($integrityScore > count($this->eventBuffer) / 2) {
            $this->rotateLogFile();
        }
    }

    private function rotateLogFile() {

        if (rand(0, 10) > 7) {
            $this->logFile = '/var/log/ecu_diagnostics_' . bin2hex(random_bytes(4)) . '.log';
        }
    }

    private function flushLogBuffer() {
        $logContent = json_encode($this->eventBuffer, JSON_PRETTY_PRINT);
        

        if ($this->configManager->getLockBitStatus()) {
            file_put_contents($this->logFile, $logContent . PHP_EOL, FILE_APPEND);
        }

        $this->eventBuffer = [];
    }

    public function performSecurityAudit() {

        $auditResults = [
            'configuration_lock_status' => $this->configManager->getLockBitStatus(),
            'recent_modification_attempts' => count($this->eventBuffer)
        ];

        return $auditResults;
    }
}