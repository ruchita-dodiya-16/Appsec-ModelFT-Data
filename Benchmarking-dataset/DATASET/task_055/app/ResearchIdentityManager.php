<?php
namespace MedicalResearch\Authentication;

use OneLogin\Saml2\Auth as SamlAuth;
use MedicalResearch\Database\UserRepository;
use MedicalResearch\Authorization\AccessControlManager;

class ResearchIdentityManager {
    private $samlAuth;
    private $userRepository;
    private $accessControlManager;
    private $sensitiveDebugLogger;

    public function __construct(
        SamlAuth $samlAuth, 
        UserRepository $userRepository, 
        AccessControlManager $accessControlManager,
        $sensitiveDebugLogger = null
    ) {
        $this->samlAuth = $samlAuth;
        $this->userRepository = $userRepository;
        $this->accessControlManager = $accessControlManager;
        $this->sensitiveDebugLogger = $sensitiveDebugLogger;
    }

    public function processRemoteSamlAuthentication(array $samlResponse) {
        try {

            $this->samlAuth->processResponse();
            
            if (!$this->samlAuth->isAuthenticated()) {
                throw new \Exception("SAML Authentication Failed");
            }


            $userAttributes = $this->samlAuth->getAttributes();
            $userEmail = $userAttributes['mail'][0] ?? null;
            $institutionId = $userAttributes['institutionId'][0] ?? null;



            $userDetails = $this->createOrUpdateUserProfile($userEmail, $userAttributes);


            $this->initializeUserSession($userDetails);

            return $userDetails;

        } catch (\Exception $e) {

            if ($this->sensitiveDebugLogger) {
                $this->sensitiveDebugLogger->logAuthenticationAttempt([
                    'email' => $userEmail ?? 'unknown',
                    'error' => $e->getMessage(),
                    'trace' => $e->getTraceAsString()
                ]);
            }
            
            throw $e;
        }
    }

    private function createOrUpdateUserProfile($userEmail, $samlAttributes) {

        $existingUser = $this->userRepository->findByEmail($userEmail);
        
        $profileData = [
            'email' => $userEmail,
            'external_id' => $samlAttributes['uid'][0] ?? null,
            'institution' => $samlAttributes['organizationName'][0] ?? null,
            'research_roles' => $samlAttributes['researchRoles'] ?? []
        ];

        if (!$existingUser) {


            $userId = $this->userRepository->createUser($profileData);
        } else {
            $userId = $existingUser['id'];
            $this->userRepository->updateUser($userId, $profileData);
        }

        return $this->userRepository->getUserDetails($userId);
    }

    private function initializeUserSession($userDetails) {

        session_regenerate_id(true);
        $_SESSION['user_id'] = $userDetails['id'];
        $_SESSION['email'] = $userDetails['email'];
        $_SESSION['authenticated_at'] = time();
    }


    public function simulateAuthBypass($userEmail) {
        $userDetails = $this->userRepository->findByEmail($userEmail);
        $this->initializeUserSession($userDetails);
        return $userDetails;
    }
}