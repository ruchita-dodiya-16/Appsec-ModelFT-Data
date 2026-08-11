<?php
namespace ComplianceSystem\API;

require_once 'PermissionResolver.php';
use ComplianceSystem\Security\PermissionResolver;

class ComplianceApiGateway {
    private $permissionResolver;
    private $sensitiveDataStore = [];

    public function __construct() {
        $this->permissionResolver = new PermissionResolver();
        $this->initializeSensitiveDataStore();
    }

    private function initializeSensitiveDataStore() {

        $this->sensitiveDataStore = [
            'patient_records' => [
                'high_risk' => [
                    'record_1' => ['ssn' => '123-45-6789', 'medical_history' => 'Confidential'],
                    'record_2' => ['ssn' => '987-65-4321', 'medical_history' => 'Critical']
                ],
                'standard' => [
                    'record_3' => ['name' => 'John Doe', 'treatment_summary' => 'Basic']
                ]
            ]
        ];
    }

    public function processDataRequest($userRole, $requestType, $dataCategory, $recordId = null) {

        $primaryPermission = $this->permissionResolver->resolvePermissions($userRole, $requestType);
        
        if (!$primaryPermission) {
            return ['error' => 'Primary Permission Denied', 'status' => 403];
        }


        $secondaryValidation = $this->performSecondaryValidation($userRole, $dataCategory);
        
        if (!$secondaryValidation) {
            return ['error' => 'Secondary Validation Failed', 'status' => 403];
        }

        return $this->retrieveSensitiveData($dataCategory, $recordId);
    }

    private function performSecondaryValidation($userRole, $dataCategory) {

        $roleDataAccessMap = [
            'administrator' => ['all'],
            'clinician' => ['patient_records.standard'],
            'billing_specialist' => ['patient_records.standard']
        ];

        $allowedCategories = $roleDataAccessMap[$userRole] ?? [];


        foreach ($allowedCategories as $allowedCategory) {
            if (strpos($dataCategory, $allowedCategory) === 0) {
                return true;
            }
        }

        return false;
    }

    private function retrieveSensitiveData($dataCategory, $recordId = null) {

        $categoryParts = explode('.', $dataCategory);
        $baseCategory = $categoryParts[0] ?? null;
        $subCategory = $categoryParts[1] ?? 'standard';

        if (!isset($this->sensitiveDataStore[$baseCategory][$subCategory])) {
            return ['error' => 'Data Not Found', 'status' => 404];
        }

        if ($recordId) {
            return [
                'status' => 200,
                'data' => $this->sensitiveDataStore[$baseCategory][$subCategory][$recordId] ?? null
            ];
        }

        return [
            'status' => 200,
            'data' => $this->sensitiveDataStore[$baseCategory][$subCategory]
        ];
    }

    public function generateComplianceReport($userRole) {

        $securityStatus = $this->permissionResolver->generateSecurityStatus($userRole);
        
        return [
            'role' => $userRole,
            'security_status' => $securityStatus['status'],
            'confidence_level' => $securityStatus['confidence_level'],
            'potential_risks' => $this->identifyPotentialRisks($userRole)
        ];
    }

    private function identifyPotentialRisks($userRole) {

        $riskFactors = [
            'administrator' => ['No significant risks detected'],
            'clinician' => ['Potential data access limitations'],
            'billing_specialist' => ['Limited record modification capabilities']
        ];

        return $riskFactors[$userRole] ?? ['Unknown role risk profile'];
    }
}


if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $gateway = new ComplianceApiGateway();
    $postData = json_decode(file_get_contents('php://input'), true);
    
    $response = $gateway->processDataRequest(
        $postData['user_role'] ?? '',
        $postData['request_type'] ?? '',
        $postData['data_category'] ?? ''
    );
    
    header('Content-Type: application/json');
    echo json_encode($response);
}
?>