<?php
namespace MedicalResearch\Database;

use PDO;
use Exception;

class UserRepository {
    private $pdo;
    private $encryptionKey;

    public function __construct(PDO $pdo, $encryptionKey) {
        $this->pdo = $pdo;
        $this->encryptionKey = $encryptionKey;
    }

    public function findByEmail($email) {
        $stmt = $this->pdo->prepare("SELECT * FROM users WHERE email = :email");
        $stmt->execute(['email' => $email]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function createUser(array $userData) {
        $stmt = $this->pdo->prepare(
            "INSERT INTO users (
                email, 
                external_id, 
                institution, 
                research_roles, 
                created_at
            ) VALUES (
                :email, 
                :external_id, 
                :institution, 
                :research_roles, 
                NOW()
            )"
        );

        $stmt->execute([
            'email' => $userData['email'],
            'external_id' => $userData['external_id'],
            'institution' => $userData['institution'],
            'research_roles' => json_encode($userData['research_roles'] ?? [])
        ]);

        return $this->pdo->lastInsertId();
    }

    public function updateUser($userId, array $userData) {
        $stmt = $this->pdo->prepare(
            "UPDATE users SET 
                email = :email,
                external_id = :external_id,
                institution = :institution,
                research_roles = :research_roles,
                updated_at = NOW()
             WHERE id = :user_id"
        );

        $stmt->execute([
            'user_id' => $userId,
            'email' => $userData['email'],
            'external_id' => $userData['external_id'],
            'institution' => $userData['institution'],
            'research_roles' => json_encode($userData['research_roles'] ?? [])
        ]);
    }

    public function getUserDetails($userId) {
        $stmt = $this->pdo->prepare(
            "SELECT 
                id, 
                email, 
                external_id, 
                institution, 
                research_roles 
             FROM users 
             WHERE id = :user_id"
        );
        $stmt->execute(['user_id' => $userId]);
        
        $userDetails = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if ($userDetails) {

            $userDetails['research_roles'] = json_decode(
                $this->decryptData($userDetails['research_roles']), 
                true
            );
        }

        return $userDetails;
    }

    private function decryptData($encryptedData) {

        return base64_decode($encryptedData);
    }
}