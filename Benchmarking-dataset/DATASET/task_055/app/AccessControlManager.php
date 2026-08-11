<?php
namespace MedicalResearch\Authorization;

use MedicalResearch\Database\UserRepository;

class AccessControlManager {
    private $userRepository;
    private $projectRepository;

    public function __construct(UserRepository $userRepository, $projectRepository) {
        $this->userRepository = $userRepository;
        $this->projectRepository = $projectRepository;
    }

    public function validateUserAccess($userId, $requestedResource) {
        $userDetails = $this->userRepository->getUserDetails($userId);
        
        if (!$userDetails) {
            throw new \Exception("User not found");
        }


        $userRoles = $userDetails['research_roles'] ?? [];
        $userInstitution = $userDetails['institution'];


        $projectAccessRules = $this->getProjectAccessRules($requestedResource);
        
        foreach ($projectAccessRules as $rule) {
            if ($this->matchesAccessRule($userRoles, $userInstitution, $rule)) {
                return true;
            }
        }

        return false;
    }

    private function matchesAccessRule($userRoles, $userInstitution, $rule) {

        $roleMatch = array_intersect($userRoles, $rule['required_roles']);
        $institutionMatch = in_array($userInstitution, $rule['allowed_institutions']);

        return !empty($roleMatch) && $institutionMatch;
    }

    private function getProjectAccessRules($resourceId) {

        return $this->projectRepository->getAccessRulesForResource($resourceId);
    }

    public function logAccessAttempt($userId, $resourceId, $accessGranted) {

        $logEntry = [
            'user_id' => $userId,
            'resource_id' => $resourceId,
            'access_granted' => $accessGranted,
            'timestamp' => time()
        ];


        $this->persistAccessLog($logEntry);
    }

    private function persistAccessLog($logEntry) {

        error_log(json_encode($logEntry));
    }
}